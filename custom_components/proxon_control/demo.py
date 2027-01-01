"""Demo mode: a Proxon unit simulated in memory, for trying the integration without one.

The simulated unit answers the same list queries as a real one (set points and data points by object and address, signed
16-bit words) and takes writes at the real write addresses, so reading, writing with read-back and every value worked out
from the raw values run exactly as with a real unit. Nothing goes over the network.

Its values move like a real installation's on a winter day: the outdoor air follows the time of day, the heat pump runs in
cycles, the hot water is heated and used for showers in the morning and evening, the rooms follow their targets, the
filters age. What is set in Home Assistant (mode, ventilation level, targets, intensive ventilation, …) is taken over and
changes how it behaves. All values are made up; none come from a real unit.
"""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
import math
import threading
from typing import Any

from . import registers as R
from .api import PATH_KEY, WriteNotAccepted

PATH_DEMO = "demo"  # the value of api.PATH_KEY in a demo reading (the connection sensor says "Demo")

# the made-up rooms: number -> (name, base target, offset, heating element released). Room 0 is the living room panel.
DEMO_ROOMS: dict[int, tuple[str, float, int, bool]] = {
    0: ("Wohnzimmer", 21.5, 0, True),
    1: ("Küche", 20.0, 0, False),
    2: ("Bad", 21.0, 2, True),
    3: ("Schlafzimmer", 20.0, -2, False),
    4: ("Kinderzimmer", 20.0, 1, True),
    5: ("Büro", 20.0, 0, False),
}
PANEL_TURN_ROOM = 4  # Kinderzimmer
PANEL_TURN_AFTER = timedelta(minutes=1)
FAN_RPM = {0: 0.0, 1: 1150.0, 2: 1600.0, 3: 2020.0, 4: 2650.0}  # by the level the unit runs at
RECOVERY = 0.8  # share of the heat the exchanger takes from the extract air
HP_ON_MINUTES, HP_OFF_MINUTES = 60, 30  # the heat pump's cycle while it heats: 16 starts a day (the page warns from 20)
DEFROST_MINUTES, DEFROST_BELOW = 7, 5.0  # the last minutes of a run defrost the evaporator when it is this cold outside
WATER_RISE = 0.06  # K a minute while the hot-water heat pump runs (a real one: about 0.03; quicker, so a visit sees it)
HEATER_RISE = 0.15  # K a minute with the immersion heater
WATER_LOSS = 0.004  # K a minute standing loss
WATER_HYSTERESIS = 4.0  # the hot-water heat pump starts this far below its target
SHOWERS = ((6 * 60 + 45, 15), (19 * 60 + 30, 15))  # (minute of the day, minutes): someone showers
MAX_STEP = 600.0  # seconds: a longer gap (Home Assistant was stopped) is simulated as this much


def _signed(word: int) -> int:
    word &= 0xFFFF
    return word - 65536 if word >= 32768 else word


def raw_words(reg: R.Reg, value: float | str) -> list[int]:
    """The words the unit holds for `value` of this register (the opposite of registers.decode / parse_values)."""
    conv = reg.conv
    if conv == "text":
        data = str(value).encode("latin-1", "replace")[: 2 * reg.length].ljust(2 * reg.length, b"\0")
        return [_signed(data[2 * k] * 256 + data[2 * k + 1]) for k in range(reg.length)]
    v = float(value)
    if conv == "u32h":  # hours -> seconds since the last 2-hour step (low), 2-hour steps (high)
        seconds = int(round(v * 3600))
        return [_signed(seconds % 7200), _signed(seconds // 7200)]
    if conv in ("water", "t300"):
        raw = round(v * 10 + 1000)
    elif conv == "div10":
        raw = round(v * 10)
    elif conv == "div100":
        raw = round(v * 100)
    elif conv == "div1000":
        raw = round(v * 1000)
    elif conv == "bool":
        raw = 1 if v else 0
    elif conv in ("x2", "u16x2"):
        raw = int(v // 2)
    else:
        raw = round(v)
    return [_signed(raw)]


_BY_WRITE = {g.write: g for g in R.REGISTERS if g.write is not None}


class DemoUnit:
    """The simulated unit: a `client` for registers.read_all / write_and_verify / read_schedule (anything with
    invoke(query, request)). `now` gives the local time (aware); the simulation follows it."""

    def __init__(self, now: Callable[[], datetime]) -> None:
        self._now = now
        self._words: dict[tuple[bool, int, int], int] = {}
        self._lock = threading.Lock()
        start = now()
        self._last = start
        # the simulation's own state (what a real unit measures)
        self.rooms = {n: 0.0 for n in DEMO_ROOMS}  # temperatures, set below
        self.water_mid, self.water_bottom = 41.0, 37.5
        self.filter_hours = 1800.0  # of 6 months (4320 h): about 105 days left
        self.hours = {"Betriebsstundenzaehler": 21840.0, "StundenVorwaerme": 12.0, "StundenKompressorKuehlen": 310.0,
                      "StundenKompressorHeizen": 8420.0, "StundenAbtauen": 196.0, "StundenStufe1": 3120.0,
                      "StundenStufe2": 9860.0, "StundenStufe3": 7240.0, "StundenStufe4": 410.0,
                      "T300StundenKompressor": 6120.0, "T300StundenHeizstab": 184.0,
                      "T300LegionellenZaehler": 98.0}  # 4 days since the last legionella heating
        self.boost_left = 0.0  # minutes of intensive ventilation left
        # a minute after the start somebody turns a room panel one degree warmer: a change from outside for the page's
        # change log (with its "put back")
        self._panel_turn_at: datetime | None = start + PANEL_TURN_AFTER
        self._fill_settings()
        for n, (_, base, offset, _ptc) in DEMO_ROOMS.items():
            self.rooms[n] = base + offset + (0.2 if n % 2 else -0.4)
        self._simulate(start, 0.0)

    # ---- the unit's memory ----

    def put(self, key: str, value: float | str) -> None:
        g = R.BY_KEY[key]
        for k, word in enumerate(raw_words(g, value)):
            self._words[(g.set_point, g.read[0], g.read[1] + k)] = word

    def get(self, key: str) -> float:
        """A setting as the unit holds it (decoded), e.g. after Home Assistant wrote it."""
        g = R.BY_KEY[key]
        out = R.decode(g.conv, self._words.get((g.set_point, *g.read), 0))
        return float(out) if out is not None else 0.0

    def _fill_settings(self) -> None:
        """Set points as a typical installation has them (all changeable from Home Assistant where the unit allows it)."""
        settings: dict[str, float | str] = {
            "Betriebsart": R.MODE_WINTER,  # winter: the level can be chosen (in ECO comfort the unit chooses it)
             "GlobalKuehlungFreigabe": 0, "Luefterstufe": 2, "GrenzwertCO2": 1100,
            "GrenzwertFeuchte": 60, "ZuluftStufe1": 35.0, "ZuluftStufe2": 50.0, "ZuluftStufe3": 70.0, "ZuluftStufe4": 90.0,
            "AbluftStufe1": 33.0, "AbluftStufe2": 48.0, "AbluftStufe3": 68.0, "AbluftStufe4": 88.0, "SollWassertemperatur": 47.0, "E-Heizstab": 0, "T300Betriebsart": 1,
            "Soll-E-Heizstab-Temperatur": 60.0, "HasCO2": 1, "Intensivlueftung": 0, "IntensivlueftungsDauer": 30,
            "IntensivlueftungsRestDauer": 0, "FilterStandzeit": 6, "Legionellenfunktion": 0, "BedienpanelGesperrt": 0,
            "PVFreigabe": 0, "T300DisplayStandby": 10, "T300AbtauStart2": -15.0, "T300AbtauStart15": -24.0, "GeraeteTyp": 1, "PTCEinschaltSchwelle": 0, "PTCAusschaltSchwelle": 0,
            "ZeitprogrammAktiv": 0, "NachtabsenkungStartH": 22, "NachtabsenkungStartM": 0, "NachtabsenkungEndeH": 6,
            "NachtabsenkungEndeM": 0, "NachtabsenkungTemperatur": 19.0, "NachtabsenkungAktiv": 0, "FirmwareVersion": 9936,
            "FirmwareT300": 38,
            # defrost and supply air settings (as on a real FWT 2.0), bypass, the living room panel's correction
            "AbtauStartDruck20": 10.0, "AbtauStartDruck80": 30.0, "AbtauEndeTemperatur": 5.5, "AbtauSperrzeit": 20,
            "AbtauKompressorLeistung": 82.0, "ZuluftMaxTemperatur": 50.0, "BypassMinFrischluft": 12.0, "BypassHysterese": 1.0,
            "NBE0Korrektur": 0.0,
        }
        for key, value in settings.items():
            self.put(key, value)
        # connected room panels: NBE2..NBE20 are bits 0..18 of the two words, NBE1 is bit 19
        bits = 0
        for n in DEMO_ROOMS:
            if n:
                bits |= 1 << (19 if n == 1 else n - 2)
        self.put("NBEverbunden0", bits & 0xFFFF)
        self.put("NBEverbunden1", bits >> 16)
        for n, (name, base, offset, ptc) in DEMO_ROOMS.items():
            self.put(f"NBE{n}name", name)
            if n == 0:
                self.put("NBE0MittelTemperatur", base)
                self.put("NBE0PTC", int(ptc))
                continue
            self.put(f"NBE{n}MittelTemperatur", base)
            self.put(f"NBE{n}OffsetTemperatur", offset)
            self.put(f"NBE{n}PTC", int(ptc))
            self.put(f"NBE{n}Tastensperre", 0)
            self.put(f"NBE{n}Korrektur", 0.0)
            self.put(f"NBE{n}LED", (offset + 4) << 8)
        # weekly ventilation schedule (switched off, so the level stays as chosen): every day 06:00-08:00 level 3,
        # 08:00-17:00 level 2, 17:00-22:00 level 3
        for d in range(7):
            for p, fields in enumerate(((6, 0, 8, 0, 3), (8, 0, 17, 0, 2), (17, 0, 22, 0, 3))):
                for f, v in enumerate(fields):
                    self.put(R.schedule_key(d, p, f), v)
        for point in R.FAULT_POINTS:
            self.put(R.fault_key(point), 0)

    # ---- the simulation ----

    def _simulate(self, now: datetime, seconds: float) -> None:
        minutes = seconds / 60
        if self._panel_turn_at is not None and now >= self._panel_turn_at:
            self._panel_turn_at = None
            key = f"NBE{PANEL_TURN_ROOM}OffsetTemperatur"
            offset = int(self.get(key))
            self.put(key, float(offset + 1 if offset < R.ROOM_OFFSET_RANGE[1] else offset - 1))
        day_minute = now.hour * 60 + now.minute + now.second / 60
        hour = day_minute / 60
        mode = int(self.get("Betriebsart"))
        off = mode == R.MODE_OFF
        # intensive ventilation runs for its duration, then switches itself off
        if self.get("Intensivlueftung"):
            if self.boost_left <= 0:
                self.boost_left = self.get("IntensivlueftungsDauer") or 30
            self.boost_left = max(0.0, self.boost_left - minutes)
            if self.boost_left <= 0:
                self.put("Intensivlueftung", 0)
        else:
            self.boost_left = 0.0
        self.put("IntensivlueftungsRestDauer", math.ceil(self.boost_left))
        level = 0 if off else 4 if self.get("Intensivlueftung") else 2 if mode == R.MODE_COMFORT else int(min(4, max(1, self.get("Luefterstufe"))))
        self.put("IstLuefterstufe", level)

        # outdoor air: about 0 °C before sunrise, 9 °C in the afternoon
        outdoor = 4.5 + 4.5 * math.sin(2 * math.pi * (hour - 9) / 24) + 0.3 * math.sin(day_minute / 7)
        # the rooms follow their targets; a released heating element helps when a room is too cold
        heat_on = not off and mode != R.MODE_SUMMER
        for n, (_, _base, _offset, _ptc) in DEMO_ROOMS.items():
            target = self.get("NBE0MittelTemperatur") if n == 0 else self.get(f"NBE{n}MittelTemperatur") + self.get(f"NBE{n}OffsetTemperatur")
            ptc = bool(self.get(f"NBE{n}PTC"))
            temp = self.rooms[n]
            heating = heat_on and ptc and temp < target - 0.3
            if heating:
                temp += 0.02 * minutes
            elif heat_on and temp < target:
                temp += 0.008 * minutes
            else:
                temp -= 0.005 * minutes
            if n == 2 and day_minute % 60 < 6:  # the bathroom window is opened for a few minutes every hour
                temp -= 0.3 * minutes
            temp = min(max(temp, 15.0), target + 1.0)
            self.rooms[n] = temp
            if n == 0:
                self.put("NBE0Temperatur", round(temp, 2))
                self.put("NBE0Status", int(heating))
            else:
                self.put(f"NBE{n}Temperatur", round(temp, 1))
                self.put(f"NBE{n}Status", int(heating))
        extract = sum(self.rooms.values()) / len(self.rooms) + 0.4

        # the heat pump heats the supply air in cycles while heating is wanted and it is cold enough outside
        cycle = day_minute % (HP_ON_MINUTES + HP_OFF_MINUTES)
        hp = level > 0 and heat_on and outdoor < 14 and cycle < HP_ON_MINUTES
        defrost = hp and outdoor < DEFROST_BELOW and cycle >= HP_ON_MINUTES - DEFROST_MINUTES
        rpm = 3300 + 450 * level + 120 * math.sin(day_minute / 3) if hp else 0.0
        recovery = RECOVERY if level else 0.0
        after_hx = outdoor + recovery * (extract - outdoor)
        supply = after_hx + (19.0 + level if hp else 0.0)
        exhaust = extract - recovery * (extract - outdoor) + (12.0 if defrost else -8.0 if hp else 0.0)
        wobble = 15 * math.sin(day_minute / 2)
        self.put("DrehzahlZuluft", round(FAN_RPM[level] + wobble) if level else 0)
        self.put("DrehzahlAbluft", round(FAN_RPM[level] + 8 - wobble) if level else 0)
        self.put("DrehzahlKompressor", round(rpm))
        for key, value in (("T3Frischluft", outdoor), ("T7Abluft", extract), ("T1Zuluft", supply), ("T4Fortluft", exhaust),
                           ("T12VorKondensator", after_hx)):
            self.put(key, round(value, 2))
        self.put("T13Kompressor", round(64 + 2 * level + 0.2 * outdoor, 2) if hp else round(extract + 3, 2))
        self.put("T14Sauggas", round(outdoor - 6, 2) if hp else round(outdoor + 1, 2))
        self.put("DruckVerdampfer", round(2.6 + 0.05 * outdoor, 3) if hp else 4.8)
        # the rest of the heat pump: evaporating a few degrees below the exhaust air, superheat around 5 K; the evaporator's
        # air pressure difference grows with its ice during a run, to the threshold where the defrost starts
        evap = (outdoor - 9) if hp else outdoor
        self.put("Verdampfungstemperatur", round(evap, 2))
        self.put("T11Sauggas", round(evap + 5.4, 2) if hp else round(outdoor + 1, 2))
        self.put("UeberhitzungIst", 5.4 if hp else 0.0)
        self.put("UeberhitzungSoll", 5.55 if hp else 0.0)
        self.put("T10Kondensator", round(supply - 1.5, 2) if hp else round(after_hx, 2))
        self.put("T5VorVerdampfer", round(exhaust + (12.0 if hp else 0.0), 2))
        self.put("T6Verdampfer", round(8.0 if defrost else evap + 0.4, 2))
        threshold = 10.0 + 20.0 * (0.2 + 0.2 * level) / 0.6 if level else 0.0  # between the 20 % and 80 % settings
        self.put("AbtauSchwelle", round(min(30.0, threshold), 2))
        iced = min(1.0, cycle / max(1, HP_ON_MINUTES - DEFROST_MINUTES)) if hp and outdoor < DEFROST_BELOW and not defrost else 0.0
        self.put("AbtauDruck", round(3.0 + iced * (min(30.0, threshold) - 3.0), 2) if level else 0.0)
        # the preheater warms the fresh air on frosty mornings (T8 after it)
        pre = outdoor < 1.0
        self.put("VorwaermeAktiv", 1.0 if pre else 0.0)
        self.put("T8NachVorwaerme", round(outdoor + (3.5 if pre else 0.2), 2))
        self.put("Waermebedarf", 64.6 if hp else 0.0)
        self.put("KompressorMaxLeistung", 72.8 if hp else 0.0)
        self.put("KompressorLeistung", 52.0 + 6 * level if hp else 0.0)
        self.put("Kuehlbetrieb4Wegeventil", 0)
        self.put("Bypass", 0)
        self.put("StatusKompressor", 4 if defrost else int(hp))
        self.put("Magnetventil", int(defrost))
        self.put("StatusVentilatoren", 3 if level else 0)
        fans_w = 14 + 9 * level ** 1.5 if level else 0.0
        comp_w = 380 + 70 * level if hp else 0.0
        self.put("LeistungLueftung", round(fans_w, 1))
        self.put("LeistungKompressor", round(comp_w, 1))
        self.put("LeistungGesamt", round(fans_w + comp_w + 12, 1))
        # people at home in the evening and at night: more CO2 and moisture
        home = 1.0 if hour >= 17 or hour < 7 else 0.35
        self.put("CurrentCO2", round(470 + 330 * home / max(1, level) + 30 * math.sin(day_minute / 11)))
        self.put("LuftfeuchteRel", round(37 + 5 * home + 2 * math.sin(day_minute / 13)))

        # hot water: heated by its heat pump (or the immersion heater), used for showers, slowly cooling down
        target = self.get("SollWassertemperatur")
        relay_hp = bool(self._words.get((False, *R.BY_KEY["T300RelaisKompressor"].read), 0))
        if not self.get("T300Betriebsart"):
            relay_hp = False
        elif self.water_mid < target - WATER_HYSTERESIS:
            relay_hp = True
        elif self.water_mid >= target:
            relay_hp = False
        heater_target = self.get("Soll-E-Heizstab-Temperatur")
        relay_heater = bool(self.get("E-Heizstab")) and self.water_mid < heater_target
        showering = any(start <= day_minute < start + length for start, length in SHOWERS)
        if relay_heater:
            self.water_mid += HEATER_RISE * minutes
            self.water_bottom += HEATER_RISE * 0.8 * minutes
        elif relay_hp:
            self.water_mid += WATER_RISE * minutes
            self.water_bottom += WATER_RISE * 1.1 * minutes
        if showering:
            self.water_mid -= 0.45 * minutes
            self.water_bottom -= 0.8 * minutes
        self.water_mid -= WATER_LOSS * minutes
        self.water_bottom -= WATER_LOSS * minutes
        top = max(target, heater_target if relay_heater else target) + 0.5
        self.water_mid = min(max(self.water_mid, 15.0), top)
        self.water_bottom = min(max(self.water_bottom, 13.0), self.water_mid - 0.5)
        self.put("WarmwasserIstTemperatur", round(self.water_mid, 1))
        self.put("WarmwasserUntenTemperatur", round(self.water_bottom, 1))
        self.put("T300RelaisKompressor", int(relay_hp))
        self.put("T300RelaisHeizstab", int(relay_heater))
        self.put("T300VorVerdampfer", round(extract - 3, 1))
        self.put("T300Verdampfer", 6.5 if relay_hp else round(extract - 4, 1))
        self.put("T300Kompressor", 71.0 if relay_hp else 24.0)
        self.put("T300Saugleitung", 8.0 if relay_hp else round(extract - 4, 1))
        self.put("T300LuefterDrehzahl", 1100 if relay_hp else 0)
        self.put("PVSignalHeizstab", 0)
        self.put("PVSignalWaermepumpe", 0)

        # counters: running hours, the filters' age
        hours = seconds / 3600
        if level:
            self.filter_hours += hours
            self.hours["Betriebsstundenzaehler"] += hours
            self.hours[f"StundenStufe{level}"] += hours
        if hp:
            self.hours["StundenKompressorHeizen"] += hours
        if relay_hp:
            self.hours["T300StundenKompressor"] += hours
        if relay_heater:
            self.hours["T300StundenHeizstab"] += hours
        self.hours["T300LegionellenZaehler"] += hours
        self.put("LaufzeitFilter", self.filter_hours)
        for key, value in self.hours.items():
            self.put(key, value)

        # the unit's clock (whole minutes, local time)
        self.put("UhrSommerzeit", 1 if now.dst() else 0)
        for key, value in (("UhrMinute", now.minute), ("UhrStunde", now.hour), ("UhrWochentag", now.isoweekday()),
                           ("UhrTag", now.day), ("UhrMonat", now.month), ("UhrJahr", now.year % 100)):
            self.put(key, value)

    def _advance(self) -> None:
        now = self._now()
        seconds = min(max((now - self._last).total_seconds(), 0.0), MAX_STEP)
        self._last = now
        self._simulate(now, seconds)

    # ---- the protocol ----

    def invoke(self, query: str, request: dict) -> dict:
        with self._lock:
            if query == R.QUERY_WRITE:
                for item in request.get("list", []):
                    g = _BY_WRITE.get((item["obj"], item["address"]))
                    if g is None:
                        continue
                    value = _signed(int(item["value"]))
                    # like a real unit: a room offset outside -3..+3 isn't taken over
                    if g.key.endswith("OffsetTemperatur") and not -3 <= value <= 3:
                        continue
                    self._words[(g.set_point, *g.read)] = value
                    if g.key == "Intensivlueftung":
                        self.boost_left = self.get("IntensivlueftungsDauer") if value else 0.0
                        self.put("IntensivlueftungsRestDauer", math.ceil(self.boost_left))
                return {"response": {"status": 0}}
            self._advance()
            sp = query == R.QUERY_SET_READ
            return {"response": {"data": [{"value": self._words.get((sp, i["obj"], i["address"]), 0)} for i in request["list"]]}}


class DemoApi:
    """The way to the simulated unit, with the same methods as the real ones (see api.py)."""

    def __init__(self, now: Callable[[], datetime]) -> None:
        self.unit = DemoUnit(now)
        self._names = R.NameCache()
        self._asked = 0
        self.resend = True  # nothing is lost here; for the switch only

    def test(self) -> dict[str, Any]:
        return self.read()

    def read(self) -> dict[str, Any]:
        self._asked += DEMO_REQUESTS
        return {**self._names.read(self.unit), PATH_KEY: PATH_DEMO}

    @property
    def link_counts(self) -> tuple[int, int]:
        """Like a unit in a home network that loses a packet now and then."""
        return self._asked, self._asked // 500

    def read_schedule(self) -> dict[str, Any]:
        return R.read_schedule(self.unit)

    def write(self, key: str, value: float) -> dict:
        """Written and read back like on a real unit (the simulated one takes values over at once)."""
        try:
            return R.write_and_verify(self.unit, key, value, attempts=1, sleep=lambda s: None)
        except R.WriteMismatch as err:
            raise WriteNotAccepted(key, err.wanted, err.got, err.values) from err

    def close(self) -> None:
        pass


DEMO_REQUESTS = 9  # of a reading
DEMO_PRICE_CT = 31  # what a kWh cost on the finished days


def demo_days(today) -> list[dict]:
    """A year of finished days for the curves, the months and the year in review: spring to autumn after the seasons (no
    compressor on warm days), then ten weeks of a winter getting colder, defrosts below 7 °C."""
    out = []
    for back in range(380, 75, -1):
        day = today - timedelta(days=back)
        t = round(9.5 - 9.0 * math.cos(2 * math.pi * (day.timetuple().tm_yday - 20) / 365) + 2.2 * math.sin(back / 3.1), 1)
        thaw = max(0, round((7.0 - t) * 1.6 + 1.5 * math.sin(back))) if t < 7 else 0
        cop = round(max(2.2, 4.6 + 0.09 * t - 0.02 * thaw), 2) if t <= 14 else None
        kwh = round(max(1.5, 42 - 1.6 * t if t <= 14 else 30 - 1.6 * t), 1)
        out.append({"d": day.isoformat(), "t": t, "cop": cop, "cop_hp": round(cop - 1.1, 2) if cop else None,
                    "kwh": kwh, "kwh_hp": round(max(0.0, 0.42 * (kwh - 9)), 1),
                    "el_h": {"0": round(1.1 * (12 - t), 2)} if t < 12 else {},
                    "thaw": thaw, "thaw_h": round(thaw * 0.12, 2), "thaw_kwh": round(thaw * 0.055, 2), "thaw_ct": round(thaw * 0.055 * DEMO_PRICE_CT, 1),
                    "rec": round(74 + 1.2 * math.sin(back / 5), 1) if t <= 14 else None, "rpm": {"2": [1560, 1548]}})
    for back in range(75, 0, -1):
        day = today - timedelta(days=back)
        t = round(9.5 - (75 - back) * 0.11 + 2.2 * math.sin(back / 3.1), 1)
        thaw = max(0, round((7.0 - t) * 1.6 + 1.5 * math.sin(back))) if t < 7 else 0
        cop = round(max(2.2, 4.6 + 0.09 * t - 0.02 * thaw), 2)
        # the immersion heater now and then on cold days, mostly from the hot-water boost (1.5 kW)
        rod_h = round(max(0.0, 0.9 * math.sin(back * 1.7) - 0.15 * t), 2) if back % 3 else 0.0
        out.append({"d": day.isoformat(), "t": t, "cop": cop, "cop_hp": round(cop - 1.1, 2), "kwh": round(42 - 1.6 * t, 1),
                    "kwh_hp": round(max(0.0, 0.42 * (33 - 1.6 * t)), 1),
                    "el_h": {"0": round(1.1 * (12 - t), 2)} if t < 12 else {},
                    "rod": (1 + (back % 2)) if rod_h else 0, "rod_h": rod_h, "rod_kwh": round(rod_h * 1.5, 2),
                    "rod_ct": round(rod_h * 1.5 * DEMO_PRICE_CT, 1) if rod_h else None, "rod_boost_h": round(rod_h * 0.7, 2) if back % 2 else 0.0,
                    "thaw": thaw, "thaw_h": round(thaw * 0.12, 2), "thaw_kwh": round(thaw * 0.055, 2), "thaw_ct": round(thaw * 0.055 * DEMO_PRICE_CT, 1),
                    "rec": round(74 + 1.2 * math.sin(back / 5), 1),
                    # level 2 most of the time; the fans speed up slowly as the filters fill (about 9 % over ten weeks)
                    "rpm": {"2": [round(1560 + (75 - back) * 1.9), round(1548 + (75 - back) * 1.9)]}})
    return out


def fill_days(measured: list[dict], today) -> list[dict]:
    """The sample year, with the values the demo has counted itself in place of the sample's."""
    have = {p.get("d"): p for p in measured if isinstance(p, dict)}
    for p in demo_days(today):
        day = {**p, **{k: v for k, v in have.get(p["d"], {}).items() if v is not None}}
        for part in ("rod", "thaw"):  # the cost of the day's own energy, not of the sample day's
            kwh = day.get(f"{part}_kwh")
            day[f"{part}_ct"] = round(kwh * DEMO_PRICE_CT, 1) if kwh else None
        have[p["d"]] = day
    return sorted(have.values(), key=lambda p: p["d"])


def demo_comfort_days(today) -> list[dict]:
    """A year of comfort per room for the demo's reviews: the bath cooler on cold days, the bedroom warm in summer, windows
    open now and then (room -> [average, h below, h above, h window open, h counted])."""
    out = []
    for back in range(380, 0, -1):
        day = today - timedelta(days=back)
        season = math.cos(2 * math.pi * (day.timetuple().tm_yday - 20) / 365)  # 1 in winter, -1 in summer
        wave = math.sin(back / 2.3)
        out.append({"d": day.isoformat(), "r": {
            "0": [round(21.4 + 0.3 * wave, 1), round(max(0, 0.6 * season + 0.4 * wave), 1), round(max(0, -1.2 * season), 1), round(0.3 + 0.3 * (back % 3 == 0), 1), 24.0],
            "1": [round(19.2 - 0.8 * season + 0.3 * wave, 1), round(max(0, 0.4 * wave), 1), round(max(0, -3.5 * season + wave), 1), round(0.8 + 0.6 * (back % 2 == 0), 1), 24.0],
            "4": [round(22.6 - 0.9 * season + 0.4 * wave, 1), round(max(0, 2.4 * season + wave), 1), round(max(0, -0.6 * season), 1), round(0.2 * (back % 4 == 0), 1), 24.0],
        }})
    return out


def demo_faults(now) -> dict:
    """A few past faults for the demo's review (times in UTC, relative to now)."""
    def ev(days: float, hours: float, t300: list[str], words: dict[str, int]) -> dict:
        start = now - timedelta(days=days)
        return {"start": start.isoformat(), "last": (start + timedelta(hours=hours)).isoformat(),
                "end": (start + timedelta(hours=hours)).isoformat(), "words": words, "t300": t300}

    return {"since": (now - timedelta(days=120)).isoformat(), "events": [
        ev(74.3, 0.4, [], {"Fehlerwort0_49": 0x0004}),
        ev(31.6, 2.2, ["sensor_t5"], {"Fehlerwort3_61": 1 << 6}),
        ev(9.2, 0.25, ["low_pressure"], {"Fehlerwort3_61": 1 << 1}),
    ]}


def demo_changes(now) -> dict:
    """A few past changes for the demo's review (times in UTC, relative to now)."""
    def ev(hours: float, item: str, old, new, src: str) -> dict:
        return {"t": (now - timedelta(hours=hours)).isoformat(), "item": item, "from": old, "to": new, "src": src}

    return {"since": (now - timedelta(days=30)).isoformat(), "events": [
        ev(70, "SollWassertemperatur", 50.0, 47.0, "ha"),
        ev(52, "Betriebsart", "eco_comfort", "winter", "other"),
        ev(26, "room2", 20.0, 22.0, "other"),
        ev(9, "Luefterstufe", 2.0, 3.0, "ha"),
        ev(2.5, "room0", 21.0, 21.5, "ha"),
    ]}


def demo_filters(now) -> dict:
    """Three past filter changes for the demo's review (times in UTC, relative to now)."""
    return {"events": [{"t": (now - timedelta(days=d)).isoformat(), "hours": h} for d, h in ((440, 4180.0), (262, 4300.0), (84, 4010.0))]}


def demo_link_hours(now) -> list[dict]:
    """The past day of the simulated home network (UTC)."""
    hour = now.replace(minute=0, second=0, microsecond=0)
    return [{"t": (hour - timedelta(hours=i)).isoformat(), "n": 60 * DEMO_REQUESTS, "r": 2 if i % 5 == 0 else 0} for i in range(23, 0, -1)]


def demo_outdoor_hours(now) -> list[dict]:
    """The past three days of the outdoor sensor check (local time): close to the weather at night, sun on the sensor by day."""
    start = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=72)
    out = []
    for i in range(72):
        t = start + timedelta(hours=i)
        d = 7.5 if 11 <= t.hour < 17 else 3.0 if t.hour in (9, 10, 17, 18) else 0.4
        out.append({"t": t.isoformat(), "h": t.hour, "d": d})
    return out


def demo_before_outage(snap: dict) -> dict:
    """The demo's settings before its break: hot water and one room set differently, so the page has something to show."""
    values, rooms = dict(snap.get("values", {})), dict(snap.get("rooms", {}))
    if isinstance(values.get("SollWassertemperatur"), (int, float)):
        values["SollWassertemperatur"] = float(values["SollWassertemperatur"]) + 3
    if rooms:
        first = sorted(rooms)[0]
        rooms[first] = float(rooms[first]) + 1
    return {**snap, "values": values, "rooms": rooms}


def demo_charges(now) -> dict:
    """Five weeks of heating the hot-water tank for the demo's review (times in UTC, relative to now): most by the heat pump
    alone, now and then with the immersion heater."""
    out = []
    for back in range(36, 0, -1):
        rod = back % 9 == 4
        start = now - timedelta(days=back) + timedelta(minutes=round(50 * math.sin(back * 1.9)))
        first, low = 41.5 + 2.0 * math.sin(back * 1.3), 31.0 + 4.0 * math.sin(back * 0.8)
        rise = (50.0 - first + 47.0 - low) / 2
        pump, heater = rise / (5.4 if rod else 3.9 + 0.2 * math.sin(back * 2.1)), 0.6 if rod else 0.0
        wh_pump, wh_rod = pump * 430, heater * 1500
        out.append({"start": start.isoformat(), "end": (start + timedelta(hours=pump)).isoformat(), "from": round(first, 1), "to": 50.0,
                    "low_from": round(low, 1), "low_to": 47.0, "pump": round(pump * 3600), "rod": round(heater * 3600),
                    "wh_pump": round(wh_pump, 1), "wh_rod": round(wh_rod, 1), "ct": round((wh_pump + wh_rod) / 1000 * 31, 1), "cut": False})
    return {"since": out[0]["start"], "events": out}


def demo_run_days(days: list[dict]) -> dict:
    """How the demo's heat pump ran on its past heating days: through when it is cold, short runs when it is mild."""
    out = []
    for p in days:
        if not isinstance(t := p.get("t"), (int, float)) or t > 14:
            continue
        classes: dict[str, list[float]] = {}
        for hour in range(24):
            now = t + 3.0 * math.sin((hour - 9) * math.pi / 12)
            share = min(1.0, max(0.03, 1.0 - (now - 1.0) / 14))
            starts = 0.0 if share >= 0.97 else share * 60 / max(14.0, 150 - 12 * (now - 1.0))  # runs of 2.5 h down to 14 min
            c = classes.setdefault(str(math.floor(now / 2) * 2), [0.0, 0.0, 0])
            c[0], c[1], c[2] = c[0] + 3600, c[1] + 3600 * share, c[2] + starts
        out.append({"d": p["d"], "c": {k: [w, round(r), round(n)] for k, (w, r, n) in classes.items()}})
    return {"days": out}


def demo_trial(now) -> dict:
    """A savings test that ended yesterday: ventilation level 1 against 2 over 16 days."""
    points = []
    for i in range(16):
        side, t = "ab"[i % 2], 3.0 + 5.0 * math.sin(i * 0.9)
        low = side == "b"
        kwh = 7.6 - 0.31 * t - (0.8 if low else 0.0) + 0.3 * math.sin(i * 4.3)
        points.append({"side": side, "start": (now - timedelta(days=17 - i)).isoformat(), "kwh": round(kwh, 2), "t": round(t, 1),
                       "co2": round((790 if low else 690) + 25 * math.sin(i * 2.7), 1), "room": round((21.2 if low else 21.4) + 0.1 * math.sin(i), 1)})
    return {"kind": "ventilation", "a": 2.0, "b": 1.0, "set": 2.0, "sections": 16, "points": points, "section": None,
            "next": now.isoformat(), "state": "done", "why": None, "repeats": 0, "extended": False,
            "begun": (now - timedelta(days=18)).isoformat(), "end": (now - timedelta(days=1)).isoformat()}
