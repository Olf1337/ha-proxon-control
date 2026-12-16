"""Summer night cooling and hot-water boost: the decision rules (no Home Assistant imports). Only the unit's own sensors are used.

Summer night cooling (operating mode "Summer" only):
  * cooling: inside (extract air T7) warmer than the wish temperature and outside (fresh air T3) at least COOL_DIFF cooler
    -> ventilation at the cooling level; goes on while inside is above wish − 0.5 °C and outside at least 1 °C cooler,
  * heat protection: inside warmer than the wish temperature and outside warmer than inside -> ventilation level 1,
  * otherwise the level from before is restored.
  A new situation has to last HOLD minutes, and the level changes at most every HOLD minutes.

Hot-water boost: hot water below the limit -> immersion heater on, until the limit is reached again -> off.
Only switched off again if the boost switched it on; at least MIN_RUN on and MIN_PAUSE off. Not during holiday mode.
A release taken back elsewhere while the water is still below the limit is set again (at most every MIN_PAUSE).
While it heats, the hot-water and heater targets are raised (BOOST_TARGETS: 55 and 60 °C; the T300 lets its heater in
only with raised targets, seen on a real unit) and put back afterwards - each only if nobody changed it meanwhile.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

# ---------------- summer night cooling ----------------
HOLD = timedelta(minutes=15)
COOL_DIFF = 3.0  # outside at least this much cooler than inside to start cooling
COOL_KEEP_DIFF = 1.0  # ... and still this much cooler to go on
TARGET_BAND = 0.5  # cooling goes on down to wish temperature − this
MODE_SUMMER = 1

COOLING = "cooling"
PROTECTING = "heat_protection"
# status
C_OFF = "off"
C_IDLE = "idle"  # nothing to do (inside cool enough / outside not cooler)
C_WAITING = "waiting"  # situation changed, waiting for HOLD
C_COOLING = "cooling"
C_PROTECTING = "heat_protection"
C_NOT_SUMMER = "not_summer"  # only in operating mode "Summer"
C_BLOCKED = "blocked"  # holiday mode, boost ventilation, values missing


@dataclass
class CoolSettings:
    on: bool = False
    wish: float = 22.0
    level: int = 3


@dataclass
class CoolState:
    mode: str | None = None  # COOLING / PROTECTING while it controls the level
    saved_level: int | None = None  # level before it took over
    last_change: datetime | None = None
    want: str | None = None  # situation seen, and since when
    want_since: datetime | None = None

    def to_dict(self) -> dict:
        return {"mode": self.mode, "saved_level": self.saved_level, "last_change": self.last_change.isoformat() if self.last_change else None}

    @classmethod
    def from_dict(cls, d: dict) -> CoolState:
        lc = d.get("last_change")
        return cls(mode=d.get("mode"), saved_level=d.get("saved_level"), last_change=datetime.fromisoformat(lc) if lc else None)


@dataclass
class CoolDecision:
    level: int | None  # level to write now (None = nothing)
    status: str
    details: dict = field(default_factory=dict)


def _situation(s: CoolSettings, st: CoolState, inside: float, outside: float) -> str | None:
    if st.mode == COOLING:
        if inside > s.wish - TARGET_BAND and outside <= inside - COOL_KEEP_DIFF:
            return COOLING
    elif inside > s.wish and outside <= inside - COOL_DIFF:
        return COOLING
    if st.mode == PROTECTING:
        if inside > s.wish - TARGET_BAND and outside >= inside:
            return PROTECTING
    elif inside > s.wish and outside >= inside + COOL_KEEP_DIFF:
        return PROTECTING
    return None


def decide_cooling(
    now: datetime, s: CoolSettings, st: CoolState, *, mode: int | None, inside: float | None, outside: float | None,
    level_now: float | None, boost: bool, holiday: bool,
) -> CoolDecision:
    details = {"inside": inside, "outside": outside}
    restore = st.saved_level if st.mode else None

    def leave(status: str, write: bool) -> CoolDecision:
        st.mode, st.saved_level, st.want, st.want_since = None, None, None, None
        st.last_change = now if restore is not None and write else st.last_change
        return CoolDecision(restore if write and restore is not None and restore != level_now else None, status, details)

    if not s.on:
        return leave(C_OFF, write=mode == MODE_SUMMER and not boost)
    if mode != MODE_SUMMER:
        return leave(C_NOT_SUMMER, write=False)  # the unit chooses the level in the other modes / it isn't summer
    if holiday or boost or inside is None or outside is None or level_now is None:
        return leave(C_BLOCKED, write=not holiday and not boost and level_now is not None)

    wanted = _situation(s, st, inside, outside)
    if wanted == st.mode:
        st.want, st.want_since = None, None
        status = {COOLING: C_COOLING, PROTECTING: C_PROTECTING}.get(st.mode or "", C_IDLE)
        # cooling level changed while cooling: follow it
        if st.mode == COOLING and int(level_now) != s.level and (st.last_change is None or now - st.last_change >= HOLD):
            st.last_change = now
            return CoolDecision(s.level, status, details)
        return CoolDecision(None, status, details)
    if st.want_since is None or st.want != wanted:
        st.want, st.want_since = wanted, now
    if now - st.want_since < HOLD or (st.last_change is not None and now - st.last_change < HOLD):
        return CoolDecision(None, C_WAITING, details)
    # the new situation has lasted long enough
    if st.mode is None:
        st.saved_level = int(level_now)
    st.want, st.want_since, st.last_change = None, None, now
    if wanted is None:
        level, st.mode, st.saved_level = st.saved_level, None, None
        return CoolDecision(level if level is not None and level != level_now else None, C_IDLE, details)
    st.mode = wanted
    level = s.level if wanted == COOLING else 1
    return CoolDecision(level if level != level_now else None, C_COOLING if wanted == COOLING else C_PROTECTING, details)


# ---------------- cooling with solar surplus ----------------
# The unit's cooling release on while there is enough solar surplus and it is warmer inside than wished (ECO comfort and
# summer only, the modes the unit cools in). Switched off again only if it switched it on - a release set by hand stays -
# once the surplus has been missing for PV_LOW_HOLD or it is cool enough, and not before PV_MIN_RUN; then PV_MIN_PAUSE off.
PV_MIN_RUN = timedelta(minutes=20)
PV_MIN_PAUSE = timedelta(minutes=10)
PV_LOW_HOLD = timedelta(minutes=10)
PV_MODES = (1, 3)  # summer, ECO comfort
PV_OFF = "off"
PV_IDLE = "idle"  # not enough surplus / cool enough
PV_COOLING = "cooling"  # cooling release switched on by the automation
PV_ALREADY_ON = "already_on"  # cooling released by hand
PV_PAUSED = "paused"
PV_NOT_MODE = "not_mode"  # only in ECO comfort and summer
PV_NO_SENSOR = "no_sensor"  # no surplus sensor chosen (or it has no value)
PV_BLOCKED = "blocked"  # holiday mode or values missing


@dataclass
class PVCoolSettings:
    on: bool = False
    surplus_w: float = 1500.0
    wish: float = 24.0


@dataclass
class PVCoolState:
    active: bool = False  # the automation switched the cooling release on
    since: datetime | None = None
    low_since: datetime | None = None  # since when there is too little surplus (or it is cool enough)
    last_stop: datetime | None = None

    def to_dict(self) -> dict:
        return {"active": self.active, "since": self.since.isoformat() if self.since else None,
                "last_stop": self.last_stop.isoformat() if self.last_stop else None}

    @classmethod
    def from_dict(cls, d: dict) -> PVCoolState:
        def t(k):
            return datetime.fromisoformat(d[k]) if d.get(k) else None
        return cls(active=bool(d.get("active")), since=t("since"), last_stop=t("last_stop"))


def decide_pv_cooling(
    now: datetime, s: PVCoolSettings, st: PVCoolState, *, mode: int | None, inside: float | None, surplus: float | None,
    released: bool | None, holiday: bool,
) -> tuple[str | None, str]:
    """("on" / "off" / None, status)."""
    def stop(status: str) -> tuple[str | None, str]:
        if st.active and released:
            st.active, st.since, st.low_since, st.last_stop = False, None, None, now
            return "off", status
        st.active, st.since, st.low_since = False, None, None
        return None, status

    if not s.on:
        return stop(PV_OFF)
    if mode is not None and mode not in PV_MODES:
        return stop(PV_NOT_MODE)
    if holiday or mode is None or inside is None or released is None:
        return stop(PV_BLOCKED)
    if st.active and not released:  # switched off by hand meanwhile: that stays
        st.active, st.since, st.low_since, st.last_stop = False, None, None, now
        return None, PV_IDLE
    if surplus is None:
        return (None, PV_COOLING) if st.active else (None, PV_NO_SENSOR)
    want = surplus >= s.surplus_w and inside > s.wish
    if st.active:
        if want or inside > s.wish - TARGET_BAND and surplus >= s.surplus_w:
            st.low_since = None
            return None, PV_COOLING
        st.low_since = st.low_since or now
        cool_enough = inside <= s.wish - TARGET_BAND
        if (cool_enough or now - st.low_since >= PV_LOW_HOLD) and now - (st.since or now) >= PV_MIN_RUN:
            return stop(PV_IDLE)
        return None, PV_COOLING
    if released:
        return None, PV_ALREADY_ON
    if not want:
        return None, PV_IDLE
    if st.last_stop is not None and now - st.last_stop < PV_MIN_PAUSE:
        return None, PV_PAUSED
    st.active, st.since, st.low_since = True, now, None
    return "on", PV_COOLING


# ---------------- no electric heating ----------------
# Like the unit's "global heating release" (which needs service access): while on, no room's electric heating element is
# released - a release switched on at a room panel is switched off again at the next check. Switching it off restores the
# releases that were on before.
H_OFF = "off"
H_LOCKED = "locked"


@dataclass
class HeatLockSettings:
    on: bool = False


@dataclass
class HeatLockState:
    active: bool = False
    saved: list[int] = field(default_factory=list)  # rooms whose release was on when it started

    def to_dict(self) -> dict:
        return {"active": self.active, "saved": list(self.saved)}

    @classmethod
    def from_dict(cls, d: dict) -> HeatLockState:
        return cls(active=bool(d.get("active")), saved=[int(n) for n in d.get("saved") or []])


def decide_heat_lock(s: HeatLockSettings, st: HeatLockState, released: dict[int, bool]) -> tuple[dict[int, int], str]:
    """{room: release to write}, status. `released`: each room's release as the unit reports it."""
    if s.on:
        if not st.active:
            st.active, st.saved = True, sorted(n for n, on in released.items() if on)
        return {n: 0 for n, on in released.items() if on}, H_LOCKED
    if st.active:
        writes = {n: 1 for n in st.saved if released.get(n) is False}
        st.active, st.saved = False, []
        return writes, H_OFF
    return {}, H_OFF


# ---------------- hot-water boost ----------------
MIN_RUN = timedelta(minutes=10)
# hot-water and heater target while the boost heats (never lowered): the highest hot-water target the unit takes; the heater
# only to 60 °C (it could take 70) - hotter water scalds at the tap without a mixing valve
BOOST_TARGETS = {"SollWassertemperatur": 55.0, "Soll-E-Heizstab-Temperatur": 60.0}
BOOST_TARGET_KEYS = tuple(BOOST_TARGETS)
MIN_PAUSE = timedelta(minutes=10)
B_OFF = "off"
B_IDLE = "idle"  # hot water warm enough
B_HEATING = "heating"  # immersion heater switched on by the boost
B_ALREADY_ON = "heater_on"  # immersion heater already on (switched on by hand or the unit)
B_PAUSED = "paused"
B_BLOCKED = "blocked"  # holiday mode or value missing


@dataclass
class BoostSettings:
    on: bool = False
    limit: float = 40.0


@dataclass
class BoostState:
    active: bool = False  # the boost switched the immersion heater on
    since: datetime | None = None
    last_stop: datetime | None = None
    saved: dict[str, float] = field(default_factory=dict)  # the targets before the boost raised them
    raised: dict[str, float] = field(default_factory=dict)  # ... and what it set them to

    def to_dict(self) -> dict:
        def iso(v):
            return v.isoformat() if v else None
        return {"active": self.active, "since": iso(self.since), "last_stop": iso(self.last_stop), "saved": dict(self.saved),
                "raised": dict(self.raised)}

    @classmethod
    def from_dict(cls, d: dict) -> BoostState:
        def dt(v):
            return datetime.fromisoformat(v) if v else None

        def nums(v):
            return {k: float(x) for k, x in (v or {}).items() if isinstance(x, (int, float))} if isinstance(v, dict) else {}
        return cls(active=bool(d.get("active")), since=dt(d.get("since")), last_stop=dt(d.get("last_stop")),
                   saved=nums(d.get("saved")), raised=nums(d.get("raised")))


def boost_raise(st: BoostState, targets: dict[str, float | None]) -> dict[str, float]:
    """The targets to raise now (not raised yet, below their highest value); remembers what they were."""
    out = {}
    for key, top in BOOST_TARGETS.items():
        now = targets.get(key)
        if key in st.raised or now is None or now >= top:
            continue
        st.saved[key], st.raised[key] = now, top
        out[key] = top
    return out


def boost_restore(st: BoostState, targets: dict[str, float | None]) -> dict[str, float]:
    """The targets to put back: only those still at what the boost set (a change made meanwhile stays). Forgets them all."""
    out = {key: st.saved[key] for key, value in st.raised.items()
           if key in st.saved and targets.get(key) is not None and abs(float(targets[key]) - value) < 0.05}  # type: ignore[arg-type]
    st.saved, st.raised = {}, {}
    return out


def decide_boost(now: datetime, s: BoostSettings, st: BoostState, *, water: float | None, heater_on: bool | None, holiday: bool) -> tuple[str | None, str]:
    """Returns (action, status); action is "on", "off" or None."""
    if not s.on or holiday:
        return ("off" if st.active else None), (B_OFF if not s.on else B_BLOCKED)
    if water is None or heater_on is None:
        return None, B_BLOCKED
    if st.active:
        if water >= s.limit and st.since is not None and now - st.since >= MIN_RUN:
            return "off", B_IDLE
        # the release was taken back elsewhere (the Proxon app, the unit, a lost write) while still below the limit:
        # released again, at most every MIN_PAUSE
        if not heater_on and water < s.limit and (st.since is None or now - st.since >= MIN_PAUSE):
            return "on", B_HEATING
        return None, B_HEATING
    if water >= s.limit:
        return None, B_IDLE
    if heater_on:
        return None, B_ALREADY_ON
    if st.last_stop is not None and now - st.last_stop < MIN_PAUSE:
        return None, B_PAUSED
    return "on", B_HEATING


# ---------------- automatic summer / winter ----------------
# Switches between the operating modes "Summer" and "Winter" by the average outdoor temperature (fresh air T3) of the last
# two days: below "winter below" -> Winter, above "summer above" -> Summer, in between nothing changes. Only while the unit
# is in Summer or Winter (ECO Comfort, Off, stove mode and holiday stay untouched), at most every MIN_SWITCH. A mode set by
# hand (at the panel, in the app or in Home Assistant) is kept for MIN_SWITCH as well.
SEASON_WINDOW = timedelta(hours=48)
SEASON_MIN_DATA = timedelta(hours=12)  # enough values for an average
SEASON_SAMPLE = timedelta(minutes=30)
SEASON_MIN_SWITCH = timedelta(hours=12)
MODE_WINTER = 2

S_OFF = "off"
S_COLLECTING = "collecting"  # not enough outdoor temperatures yet
S_SUMMER = "summer"
S_WINTER = "winter"
S_MANUAL = "other_mode"  # the unit is in ECO Comfort / Off / stove mode: left alone
S_BLOCKED = "blocked"  # holiday mode, values missing


@dataclass
class SeasonSettings:
    on: bool = False
    winter_below: float = 14.0
    summer_above: float = 17.0


@dataclass
class SeasonState:
    samples: list[tuple[datetime, float]] = field(default_factory=list)
    last_switch: datetime | None = None  # last change of the mode, by this automatic or by hand
    last_mode: int | None = None  # the mode seen (or written) last

    def to_dict(self) -> dict:
        return {
            "samples": [[t.isoformat(), v] for t, v in self.samples],
            "last_switch": self.last_switch.isoformat() if self.last_switch else None,
            "last_mode": self.last_mode,
        }

    @classmethod
    def from_dict(cls, d: dict) -> SeasonState:
        samples = []
        for item in d.get("samples") or []:
            try:
                samples.append((datetime.fromisoformat(item[0]), float(item[1])))
            except (TypeError, ValueError, IndexError):
                continue
        ls = d.get("last_switch")
        lm = d.get("last_mode")
        return cls(samples=samples, last_switch=datetime.fromisoformat(ls) if ls else None, last_mode=int(lm) if lm is not None else None)


def season_average(st: SeasonState, now: datetime) -> float | None:
    """Average outdoor temperature of the last two days, once at least 12 hours are known."""
    st.samples = [(t, v) for t, v in st.samples if now - t <= SEASON_WINDOW]
    if not st.samples or now - st.samples[0][0] < SEASON_MIN_DATA:
        return None
    return round(sum(v for _, v in st.samples) / len(st.samples), 1)


def decide_season(
    now: datetime, s: SeasonSettings, st: SeasonState, *, mode: int | None, outside: float | None, holiday: bool,
) -> tuple[int | None, str, dict]:
    """Returns (mode to write or None, status, details). Outdoor temperatures are collected even while switched off."""
    if outside is not None and (not st.samples or now - st.samples[-1][0] >= SEASON_SAMPLE):
        st.samples.append((now, float(outside)))
    avg = season_average(st, now)
    details = {"average_outdoor": avg, "hours_known": round((now - st.samples[0][0]).total_seconds() / 3600, 1) if st.samples else 0}
    if mode is not None:
        if st.last_mode is not None and mode != st.last_mode:
            st.last_switch = now  # changed by hand: keep it for a while
        st.last_mode = mode
    if not s.on:
        return None, S_OFF, details
    if holiday or mode is None:
        return None, S_BLOCKED, details
    if mode not in (MODE_SUMMER, MODE_WINTER):
        return None, S_MANUAL, details
    current = S_SUMMER if mode == MODE_SUMMER else S_WINTER
    if avg is None:
        return None, S_COLLECTING, details
    if st.last_switch is not None and now - st.last_switch < SEASON_MIN_SWITCH:
        return None, current, details
    if mode == MODE_WINTER and avg > s.summer_above:
        st.last_switch, st.last_mode = now, MODE_SUMMER
        return MODE_SUMMER, S_SUMMER, details
    if mode == MODE_SUMMER and avg < s.winter_below:
        st.last_switch, st.last_mode = now, MODE_WINTER
        return MODE_WINTER, S_WINTER, details
    return None, current, details
