"""The savings test (trial.py): its arithmetic, the changes at noon, what disturbs or ends it, and putting the old value back."""
from datetime import datetime, timedelta
import math

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
import pytest

from custom_components.proxon_control import trial as T
from custom_components.proxon_control import why as W
from custom_components.proxon_control.registers import MODE_WINTER

from .test_comfort import set_raw
from .test_integration import call, setup
from .test_v09 import state

STEP = timedelta(minutes=10)


def points(diff: float, noise: float, n: int = 16) -> list[dict]:
    return [{"side": "ab"[i % 2], "t": 4 + 5 * math.sin(i * 0.9), "kwh": 7 - 0.3 * (4 + 5 * math.sin(i * 0.9)) + diff * (i % 2) + noise * math.sin(i * 4.3)}
            for i in range(n)]


def test_a_real_saving_is_found_whatever_the_weather() -> None:
    r = T.evaluate(points(-0.8, 0.2))
    assert r["clear"] and r["diff"] == pytest.approx(-0.8, abs=0.15) and r["slope"] == pytest.approx(-0.3, abs=0.03)
    # b had only the cold days: the plain averages say "more", the weather taken out says "less"
    cold = [{"side": s, "t": t, "kwh": 7 - 0.3 * t - (0.5 if s == "b" else 0) + e} for s, t, e in
            [("a", 8, .05), ("a", 9, -.05), ("a", 5, 0), ("a", 7, .04), ("b", 0, -.04), ("b", 2, .05), ("b", 4, 0), ("b", 1, -.03)]]
    r = T.evaluate(cold)
    assert r["clear"] and r["diff"] == pytest.approx(-0.5, abs=0.15)


def test_noise_is_no_clear_difference() -> None:
    r = T.evaluate(points(-0.1, 0.9))
    assert not r["clear"] and r["range"] > abs(r["diff"])
    assert T.evaluate(points(-1, 0.1, 5)) is None  # b has two points only
    assert T.evaluate([{**p, "t": None} for p in points(-3, 0.1)])["clear"]  # no outdoor sensor: without the weather


def test_the_range_holds_what_it_says() -> None:
    """Without any difference, about 1 test in 20 may find one."""
    import random
    rnd = random.Random(5)
    wrong = sum(T.evaluate([{"side": "ab"[i % 2], "t": (t := rnd.gauss(4, 4)), "kwh": 7 - 0.3 * t + rnd.gauss(0, 0.6)} for i in range(16)])["clear"] for _ in range(2000))
    assert 60 < wrong < 145


def test_next_noon() -> None:
    zone = dt_util.get_time_zone("Europe/Berlin")
    assert T.next_noon(datetime(2026, 12, 23, 11, 59, tzinfo=zone)) == datetime(2026, 12, 23, 12, tzinfo=zone)
    assert T.next_noon(datetime(2026, 12, 23, 12, 0, tzinfo=zone)) == datetime(2026, 12, 24, 12, tzinfo=zone)


async def ready(hass: HomeAssistant, **raw):
    """A unit in winter mode at level 2, the test's checks made by hand."""
    entry = await setup(hass)
    c = entry.runtime_data
    c.trial._busy = True  # not by itself
    c.data = {**c.data, "Betriebsart": MODE_WINTER, "ZeitprogrammAktiv": 0, "LeistungKompressor": 200.0, "LeistungLueftung": 50.0, "T3Frischluft": 3.0, **raw}
    if c.data["Luefterstufe"] != 2:
        await c.async_write("Luefterstufe", 2)
    return c


async def go(c, now: datetime, hours: float, **data) -> datetime:
    """The readings of the next hours."""
    for _ in range(round(hours * 6)):
        now += STEP
        # what a refresh after a write reads of the simulated unit isn't this test's winter day
        c.data = {**c.data, "Betriebsart": MODE_WINTER, "ZeitprogrammAktiv": 0, "LeistungKompressor": 200.0 if c.data["Luefterstufe"] == 2 else 150.0,
                  "LeistungLueftung": 50.0, "T3Frischluft": 3.0, **data}
        await c.trial._check(now)
    return now


async def begin(c, kind: str = "ventilation", b: float = 1) -> datetime:
    """Begun, and gone on to the first section."""
    await c.trial.async_begin(kind, b)
    noon = datetime.fromisoformat(c.trial.run["next"])
    await go(c, noon - 2 * STEP, 1)
    return noon - 2 * STEP + timedelta(hours=1)


async def test_it_changes_at_noon_and_puts_the_old_level_back(hass: HomeAssistant, device) -> None:
    c = await ready(hass)
    tr = c.trial
    now = await begin(c)
    assert tr.status == "running" and tr.run["section"]["side"] == "a" and c.data["Luefterstufe"] == 2 and not tr.holds
    now = await go(c, now, 24)
    assert len(tr.run["points"]) == 1 and tr.run["section"]["side"] == "b" and c.data["Luefterstufe"] == 1 and tr.holds
    assert W.fan(c)["reason"] == "trial" and W.fan(c)["back"] == 2
    assert tr.run["points"][0]["kwh"] == pytest.approx(6.0, abs=0.05) and tr.run["points"][0]["t"] == 3.0  # 250 W all day
    now = await go(c, now, 24 * 15)
    assert tr.status == "done" and len(tr.run["points"]) == 16 and c.data["Luefterstufe"] == 2 and tr.back is None
    r = tr.attributes()["result"]
    assert r["diff"] == pytest.approx(-1.2, abs=0.05) and r["clear"]
    await tr.async_finish("b")
    assert c.data["Luefterstufe"] == 1 and tr.run is None and tr.last["kept"] == "b" and tr.status == "off"


async def test_extend_once(hass: HomeAssistant, device) -> None:
    c = await ready(hass)
    tr = c.trial
    now = await go(c, await begin(c), 24 * 16)
    assert tr.status == "done"
    await tr.async_finish("extend")
    assert tr.active and tr.run["sections"] == 24
    tr.run["next"] = T.next_noon(now).isoformat()
    await go(c, now, 24 * 9)
    assert tr.status == "done" and len(tr.run["points"]) == 24
    with pytest.raises(HomeAssistantError):
        await tr.async_finish("extend")


async def test_a_level_set_by_hand_ends_it_and_stays(hass: HomeAssistant, device) -> None:
    c = await ready(hass)
    now = await go(c, await begin(c), 24)
    assert c.data["Luefterstufe"] == 1
    set_raw(device, Luefterstufe=3)
    await go(c, now, 1, Luefterstufe=3)
    assert (c.trial.status, c.trial.run["why"]) == ("ended", "changed") and c.data["Luefterstufe"] == 3 and c.trial.back is None
    await c.trial.async_finish("a")
    assert c.trial.last["kept"] is None and c.data["Luefterstufe"] == 3


async def test_a_disturbed_section_is_done_again(hass: HomeAssistant, device) -> None:
    c = await ready(hass)
    tr = c.trial
    now = await go(c, await begin(c), 24)
    c.party._state["active"] = True
    now = await go(c, now, 4)
    assert tr.status == "paused" and tr.why == "party" and tr.run["repeats"] == 1 and len(tr.run["points"]) == 1
    c.party._state["active"] = False
    now = await go(c, now, 1)
    assert tr.status == "waiting"
    now = await go(c, now, 24)
    assert tr.run["section"]["side"] == "b" and len(tr.run["points"]) == 1
    # hardly anything seen of a section: again as well
    now += timedelta(hours=20)
    await go(c, now, 6)
    assert len(tr.run["points"]) == 1 and tr.run["repeats"] == 2


async def test_mould_ends_it_with_the_old_level(hass: HomeAssistant, device) -> None:
    c = await ready(hass)
    now = await go(c, await begin(c), 24)
    assert c.data["Luefterstufe"] == 1
    c.mold.at_risk = lambda: [0]
    c.mold_vent = True  # its automation is on, or it would take the level back by itself
    c.mold_raised = (1, 2)  # the mould watch has raised the fans: they must not go down to 1 again afterwards
    await c.async_write("Luefterstufe", 2)
    await go(c, now, 0.5)
    assert (c.trial.status, c.trial.run["why"]) == ("ended", "mold") and c.data["Luefterstufe"] == 2 and c.mold_raised is None and c.trial.back is None


async def test_stop_waits_for_the_holiday_to_end(hass: HomeAssistant, device, monkeypatch) -> None:
    c = await ready(hass)
    tr = c.trial
    now = await go(c, await begin(c), 24)
    monkeypatch.setattr(type(c.holiday), "active", property(lambda self: True))
    await tr.async_stop()
    assert tr.run is None and tr.back and c.data["Luefterstufe"] == 1 and tr.holds  # holiday mode holds the level
    with pytest.raises(HomeAssistantError):
        await tr.async_begin("ventilation", 3)
    monkeypatch.setattr(type(c.holiday), "active", property(lambda self: False))
    tr._disturbed_at = now
    await go(c, now, 1)
    assert tr.back is None and c.data["Luefterstufe"] == 2


async def test_a_failed_write_is_tried_again(hass: HomeAssistant, device, monkeypatch) -> None:
    c = await ready(hass)
    tr = c.trial
    now = await go(c, await begin(c), 24)
    write = c.async_write

    async def broken(key, value):
        raise HomeAssistantError("no")
    monkeypatch.setattr(c, "async_write", broken)
    await tr.async_stop()
    assert tr.back and c.data["Luefterstufe"] == 1
    monkeypatch.setattr(c, "async_write", write)
    tr._tried_at = now
    await go(c, now, 0.5)
    assert tr.back is None and c.data["Luefterstufe"] == 2


async def test_hot_water_counts_from_the_second_day(hass: HomeAssistant, device) -> None:
    c = await ready(hass)
    tr = c.trial
    await c.async_write("SollWassertemperatur", 47)
    c.data = {**c.data, "T300Betriebsart": 1}
    a = c.data["SollWassertemperatur"]
    assert a == 47
    data = {"T300Betriebsart": 1, "WarmwasserIstTemperatur": 45.0, "LeistungWarmwasserWP": 100.0, "LeistungHeizstab": 0.0}
    await tr.async_begin("water", a - 3)
    noon = datetime.fromisoformat(tr.run["next"])
    now = await go(c, noon - STEP, 20, **data)
    assert tr.run["section"]["h"] == 0
    now = await go(c, now, 54, **data)
    assert tr.run["points"][0]["kwh"] == pytest.approx(2.4, abs=0.02) and c.data["SollWassertemperatur"] == a - 3
    await go(c, now, 1, **{**data, "WarmwasserIstTemperatur": 60.0})  # legionella heating by the unit itself
    assert tr.status == "paused" and tr.why == "legionella"


NIGHT = {"NachtabsenkungTemperatur": 18.0, "NachtabsenkungStartH": 22.0, "NachtabsenkungStartM": 0.0, "NachtabsenkungEndeH": 6.0, "NachtabsenkungEndeM": 0.0}


async def test_night_setback_on_and_off(hass: HomeAssistant, device) -> None:
    c = await ready(hass, **NIGHT)
    await c.async_write("NachtabsenkungAktiv", 0)
    c.data = {**c.data, **NIGHT, "Betriebsart": MODE_WINTER, "ZeitprogrammAktiv": 1, "T3Frischluft": 3.0}  # the ventilation's schedule doesn't matter here
    tr = c.trial
    for key, value, why in (("Betriebsart", 1, "no_heating"), ("T3Frischluft", 17.0, "too_warm"), ("NachtabsenkungEndeH", 22.0, "no_night")):
        before = c.data
        c.data = {**before, key: value}
        assert tr.blocker("night") == why
        c.data = before
    await tr.async_begin("night", 1)
    now = await go(c, datetime.fromisoformat(tr.run["next"]) - STEP, 25, **NIGHT)
    assert len(tr.run["points"]) == 1 and c.data["NachtabsenkungAktiv"] == 1 and "co2" not in tr.run["points"][0]
    # other times midway: the days don't belong together any more
    await go(c, now, 0.5, **{**NIGHT, "NachtabsenkungEndeH": 5.0})
    assert (tr.status, tr.run["why"]) == ("ended", "changed_night") and c.data["NachtabsenkungAktiv"] == 0 and tr.back is None


async def test_night_setback_ends_at_mould_risk(hass: HomeAssistant, device) -> None:
    c = await ready(hass, **NIGHT)
    await c.async_write("NachtabsenkungAktiv", 0)
    c.data = {**c.data, **NIGHT, "Betriebsart": MODE_WINTER, "T3Frischluft": 3.0}
    await c.trial.async_begin("night", 1)
    now = await go(c, datetime.fromisoformat(c.trial.run["next"]) - STEP, 25, **NIGHT)
    c.mold.at_risk, c.mold_vent, c.mold_raised = (lambda: [0]), True, (2, 3)  # the mould watch keeps its raised level
    await go(c, now, 0.5, **NIGHT)
    assert (c.trial.status, c.trial.run["why"]) == ("ended", "mold") and c.data["NachtabsenkungAktiv"] == 0 and c.mold_raised == (2, 3)


async def test_what_keeps_it_from_beginning(hass: HomeAssistant, device) -> None:
    c = await ready(hass)
    c.data = {**c.data, "ZeitprogrammAktiv": 1}
    with pytest.raises(HomeAssistantError):
        await c.trial.async_begin("ventilation", 1)
    c.data = {**c.data, "ZeitprogrammAktiv": 0}
    for wrong in (2, 0, 5, 1.5):
        with pytest.raises(HomeAssistantError):
            await c.trial.async_begin("ventilation", wrong)
    assert c.trial.status == "off"


async def test_kept_over_a_restart_and_the_actions(hass: HomeAssistant, device) -> None:
    c = await ready(hass)
    await call(hass, "proxon_control", "start_savings_test", kind="ventilation", value=1)
    assert state(hass, "sensor", "Sparversuch").state == "waiting"
    other = T.Trial(hass, c, c.entry.entry_id)
    await other.async_load()
    assert other.run == c.trial.run and other.status == "waiting"
    await call(hass, "proxon_control", "stop_savings_test")
    s = state(hass, "sensor", "Sparversuch")
    assert s.state == "off" and s.attributes["kinds"]["ventilation"]["now"] == 2
    with pytest.raises(HomeAssistantError):
        await call(hass, "proxon_control", "finish_savings_test", choice="a")
