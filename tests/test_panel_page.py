"""The "Proxon" page in a real browser, at phone and desktop width, with the entities of a set-up test unit: it loads
without errors, nothing runs out sideways, a swipe over a card changes nothing, − and + do, a refused action shows the
page's hint, a switched-on function shows as a chip, and every settings section fits.

Needs Playwright and Google Chrome (installed on GitHub's runners); without them the test is skipped. The browser runs
in its own process (tests/panel_page.py).
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from homeassistant.core import HomeAssistant
import pytest

from custom_components.proxon_control import panel as P

from .test_integration import setup

pytest.importorskip("playwright")
CHROME = any(Path(p).exists() for p in ("/Applications/Google Chrome.app", "/opt/google/chrome/chrome")) or shutil.which("google-chrome")
pytestmark = pytest.mark.skipif(not CHROME, reason="Google Chrome is not installed")
HERE = Path(__file__).parent


def _browse(data: dict, tmp: Path) -> dict:
    (tmp / "input.json").write_text(json.dumps(data), encoding="utf-8")

    def one(width: str) -> dict:
        done = subprocess.run([sys.executable, str(HERE / "panel_page.py"), str(tmp / "input.json"), width],  # noqa: S603 - our own script
                              capture_output=True, text=True, timeout=400, check=False)
        assert done.returncode == 0, done.stderr[-2000:]
        return json.loads(done.stdout)

    with ThreadPoolExecutor() as pool:  # each width in its own browser, at the same time
        phone, wide = pool.map(one, ("phone", "wide"))
    return {**phone, **wide}


@pytest.mark.timeout(480)
async def test_page_in_a_browser(hass: HomeAssistant, device, tmp_path: Path) -> None:
    entry = await setup(hass)
    config = {**P.panel_config(hass, entry), "version": "test"}
    states = {s.entity_id: {"entity_id": s.entity_id, "state": s.state, "attributes": dict(s.attributes)} for s in hass.states.async_all()}
    # a month of days for the year in review (COP curve, months)
    from datetime import date, timedelta

    from .test_integration import eid
    days = [{"d": (date.today() - timedelta(days=b)).isoformat(), "t": 1.0 + b % 5, "cop": 3.8, "kwh": 46.0 - 2 * (1 + b % 5), "thaw": b % 4, "thaw_kwh": 0.2,
             "rec": 75.0} for b in range(30, 0, -1)]
    states[eid(hass, "sensor", "COPWaermepumpeHeute")]["attributes"]["days"] = days
    states[eid(hass, "sensor", "Meilensteine")]["attributes"].update({"reached": [{"id": "heat_1000", "kind": "heat", "v": 1000, "d": "2026-01-25"},
        {"id": "co2_1000", "kind": "co2", "v": 1000, "d": "2026-03-02"}], "next": {"id": "heat_5000", "kind": "heat", "v": 5000, "p": 0.42}})
    # comfort per room for the same days: a seventh card in the reviews
    states[eid(hass, "sensor", "KomfortGestern")]["attributes"]["days"] = [{"d": p["d"], "r": {"0": [21.2, 1.0, 0.0, 0.5, 24.0], "1": [19.0, 0.0, 2.0, 1.0, 24.0]}} for p in days]
    data = json.loads(json.dumps({"config": config, "states": states, "script": str(P.FRONTEND_DIR / "proxon-panel.js"),
                                 "card": str(P.FRONTEND_DIR / "proxon-card.js")}, default=str))
    result = await hass.async_add_executor_job(_browse, data, tmp_path)

    own = {"config_entry_id": entry.entry_id}  # which unit the integration's actions mean
    for width, r in result.items():
        assert r["errors"] == [], f"{width}: errors in the page"
        assert r["overflow_home"] <= 0, f"{width}: the home page runs out sideways"
        hd = r["heads"]
        assert hd["grew"] == 0 and hd["fits"], f"{width}: a long status line widens the page {hd}"
        assert hd["opens"] and all(o == ["opens", True, False] for o in hd["opens"]) and hd["switches"] and all(hd["switches"]), f"{width}: links and switches {hd}"
        fo, phone = r["fold"], width == "phone"
        assert fo["start"] == [False, False] and fo["say"] == "Weniger zeigen" and fo["say2"] == ["Mehr zeigen", "false"], f"{width}: fold {fo}"
        assert not fo["pair"] and fo["one"] == [False, True] and fo["saved"] == ["water"], f"{width}: fold {fo}"
        assert fo["shorter"] and not fo["sheet"] and not fo["gone"] and fo["stay"] and fo["wide"] <= 0, f"{width}: fold {fo}"
        assert fo["both"] == [True, True] and not fo["picture"] and (fo["temps"], fo["chips"]) == ((2, False) if phone else (4, True)), f"{width}: fold {fo}"
        assert fo["end"] == [[False, False], []], f"{width}: fold {fo}"
        if phone:
            assert all(v[0] and v[1] == [] and v[2] and v[3] <= 0 for v in r["narrow"].values()), f"{width}: narrow phones {r['narrow']}"
        if not phone:
            assert r["fold_pair"] == [True, [False, False], [True, True], [False, False]], f"{width}: fold side by side {r['fold_pair']}"
        assert r["sliders"] == 0, f"{width}: a slider is back"
        grid, temps, in_picture = r["unit_temps"]
        assert all(v.endswith("°") for v in temps) and len(temps) == 4, f"{width}: {r['unit_temps']}"
        # a phone: the four air values as tiles below the picture; wide: in the corners of the (cropped, larger) picture
        assert (grid, in_picture) == (("grid", "none") if width == "phone" else ("block", "none")), f"{width}: {r['unit_temps']}"
        assert r["calls_after_swipes"] == [], f"{width}: a swipe over a card changed a value"
        step = r["water_step"]
        assert not step["sheet_open"], f"{width}: + opened the sheet"
        assert [c[:2] for c in step["calls"]] == [["number", "set_value"]], f"{width}: two taps are sent once: {step['calls']}"
        assert float(step["calls"][0][2]["value"]) == float(step["before"].rstrip("°")) + 2
        assert r["toast"] == [False, "Sensor fehlt"], f"{width}: a refused action shows the page's hint"
        lv = r["level"]
        assert lv["buttons"] == 4, f"{width}: the fan level has four buttons"
        assert r["level_eco"], f"{width}: in ECO comfort mode the unit chooses the level (buttons disabled)"
        assert not lv["auto"], f"{width}: in another mode the level can be chosen"
        assert [c[:2] + [c[2]["value"]] for c in lv["calls"]] == [["number", "set_value", lv["chosen"]]], f"{width}: {lv}"
        assert r["legCheck"] == [["warn", "länger als 7 Tage her"], ["off", "Prüfung ausgeschaltet"]], f"{width}: legionella check {r['legCheck']}"
        assert any(c.startswith("Legionellenschutz") for c in r["chips"]), f"{width}: no chip for a switched-on function"
        assert r["chip_opens"] == ["settings", "auto"]
        assert {"vent", "water", "auto", "coolrel"} <= set(r["sections"])
        en = r["energy"]
        assert en["shown"] and en["parts"] == ["comp", "vent", "water"] and en["overflow"] <= 0, f"{width}: energy tab {en}"
        assert en["week"][0] == 7 and en["week"][1].endswith("kWh") and en["week"][2], f"{width}: a column per weekday {en}"
        assert 28 <= en["month"][0] <= 31 and en["year"][0] == 12, f"{width}: a column per day / month {en}"
        title, empty, no_further = r["energy_empty_year"]
        assert int(title) == datetime.now().year - 1 and not empty and no_further, f"{width}: a year without statistics"
        total, key, filled = r["energy_year"]
        # each counter rose 120.5 kWh (January and June): compressor, ventilation, hot water (heat pump + heater) = 4 x 120.5
        assert total.startswith("482") and "Warmwasser (geschätzt) 241 kWh" in key and filled == 2, f"{width}: {r['energy_year']}"
        tz = r["energy_tz"]
        assert tz["cols"][0] == 1 and tz["cols"][1] == 1 and sum(tz["cols"][2:]) == 0, f"{width}: rows by HA's days {tz}"
        assert tz["total"].startswith("14") and "2,00" in tz["sub"], f"{width}: cost of its time + fixed price before {tz}"
        csv = r["energy_csv"]
        lines = csv["text"].lstrip("\ufeff").splitlines()
        assert csv["name"].startswith("proxon-energie-") and csv["name"].endswith(".csv"), f"{width}: {csv}"
        assert lines[0].startswith("Datum;Kompressor") and lines[0].endswith("Summe (kWh)") and len(lines) == 8, f"{width}: {lines}"
        assert lines[1].split(";")[1] == "10,000" and lines[2].split(";")[-1] == "4,000", f"{width}: a day's kWh {lines}"
        failed_shown, empty_hidden, prev_disabled = r["energy_failed"]
        assert not failed_shown and empty_hidden and not prev_disabled, f"{width}: a failed query {r['energy_failed']}"
        assert any("@" in tag for tag in r["energy_tags"]), f"{width}: the running period is fetched per hour {r['energy_tags']}"
        assert r["cost_none"]["hint"], f"{width}: no price, no costs: a hint"
        c = r["cost"]
        assert not c["hint"] and len(c["rows"]) == 4, f"{width}: costs so far {c}"
        assert c["today"] == 4 and "1,00" in c["rows"][0], f"{width}: today 4 kWh x 25 ct = 1,00 € {c}"
        rf = r["relief"]
        assert rf["on"] == [True, True, True] and rf["others"] == [False, False] and rf["key"] and rf["well"] and rf["glide"] and rf["overflow"] <= 0, f"{width}: relief {rf}"
        assert rf["heat"] and all(has == heats for has, heats in rf["heat"]), f"{width}: heating rooms {rf}"
        li = r["life"]
        assert li["colors"] == ["#125c4f", "#0b53ae", "#8a3a0c", "#a01548"] and li["tank"] in (None, [True, False]), f"{width}: colour and tank {li}"
        assert li["roll"][0] == li["settled"][0] == "21,6" and li["roll"][1] == 1 and li["settled"][1] == 0, f"{width}: rolling figures {li}"
        sh = li["sheet"]
        assert sh[0] == 0 and sh[1].startswith("Jetzt 21,6°") and sh[2:5] == ["21,9°", 1, True] and sh[5] >= 1 and sh[6] == 0, f"{width}: rolling figures in the room's window {li}"
        dk = r["desk"]
        assert dk["on"] and dk["top"] == "none" and dk["supply"].startswith("46") and dk["water"][0].isdigit(), f"{width}: desk {dk}"
        assert dk["channels"] == dk["rooms"] > 0 and dk["overflow"] <= 0 and dk["level"] == [3], f"{width}: desk {dk}"
        assert dk["quiet"] == 0 and dk["back"], f"{width}: desk {dk}"
        if width == "phone":
            assert dk["nav"][0] and dk["nav"][1] and dk["nav"][2].endswith("px"), f"{width}: desk bar {dk}"
            assert dk["navLast"] == [True, True] and dk["navFirst"] and dk["navGo"] == "water", f"{width}: desk bar {dk}"
        else:
            assert dk["nav"] == [False, None, ""], f"{width}: no desk bar {dk}"
        csv = r["energy_csv_cmp"]
        assert csv[0].endswith(";Summe (kWh);Vorwoche (kWh)") and csv[1].endswith(";10,000;5,000") and csv[2].endswith(";4,000;5,000"), csv
        assert r["water_gap"] < 40, f"{width}: empty strip below the hot-water target ({r['water_gap']} px)"
        assert r["cool_chip"] and "freigegeben" in r["cool_chip"][0], r["cool_chip"]
        assert r["relay"] == ["Wärmepumpe läuft", "Heizstab heizt", None], r["relay"]
        assert r["full_at"].startswith("Wärmepumpe läuft, voll ca. "), r["full_at"]
        rc = r["relay_class"]
        assert "tap" in rc[0] and "heater" not in rc[0] and "heater" in rc[1], rc
        tap = r["relay_tap"]
        assert tap[0].startswith("heute ") and (" h" in tap[0] or " min" in tap[0]) and not tap[1] and tap[2] == "Wärmepumpe läuft", tap
        hl = r["hot_liters"]
        assert hl[0][0] == "≈ 75 l" and hl[0][1] == "warm genug zum Duschen" and hl[1][1] == "warmes Wasser im Speicher", hl
        assert r["shower_rows"] == [True, True], r["shower_rows"]
        dn = r["demo_note"]
        assert dn[0][0] is True and dn[1][0] is False and dn[1][1].startswith("Demo: alle Werte sind simuliert") and "Echte Anlage verbinden" in dn[1][1], dn
        off = r["offline"]
        assert off[0][0] is None and off[0][1] != "Keine Verbindung", off
        assert off[1][0].startswith("Keine Verbindung zur Anlage seit ") and off[1][1] == "Keine Verbindung" and off[2][0].startswith("Keine Verbindung"), off
        fl = r["filters"]
        assert fl[0] == [False, False, ""] and fl[1] == [True, False, "Filter bald wechseln"] and fl[2] == fl[3] == [False, True, "Filterwechsel fällig"], fl
        assert r["filter_days"] == ["noch 109 Tage", "noch 109 Tage"], r["filter_days"]
        assert r["port_hints"][0] in ("zu", "offen") and r["port_hints"][1].startswith("Wärmepumpe"), r["port_hints"]
        E = data["config"]["entities"]
        wt = r["water_tap"]
        assert wt[0] == [E["WarmwasserIstTemperatur"], E["WarmwasserUntenTemperatur"], E["WarmwasserDuschminuten"], E["WarmwasserLadezustand"]] and not wt[1], wt
        assert r["vent_key"] == ["Lüftung", "Lüftung"], r["vent_key"]
        ct = r["chip_tap"]
        assert ct[0] == [E.get(k) for k in ("DrehzahlKompressor", "T13Kompressor", "DruckVerdampfer", "LeistungKompressor", "Bypass",
                                            "Waermerueckgewinnung")] and not ct[1], ct
        assert ct[2] == "aus" or re.fullmatch(r"[\d.]+\sU/min( \(\d+\s%\))?", ct[2]), ct
        hi = r["hist"]
        assert hi["day"] == "Heute" and hi["line"] and hi["next"] and "Min 20,0°" in hi["sum"] and "Max 22,0°" in hi["sum"], hi
        assert hi["cur"].endswith("\u2002\u200220,0°") and hi["back"] == 24 and hi["day2"] == "Gestern" and hi["ha"] == [E["T7Abluft"]], hi
        assert hi["bars"] == 1 and re.match(r"on (\d+ h )?\d+ min1-mal$", hi["bsum"]), hi
        ev = hi["ev"]
        assert ev["none"][0] is True and ev["none"][1] == "0 0 680 158", ev
        assert [x[:5] for x in ev["room"][0]] == ["21:00", "21:10", "23:30"] and "von 21" in ev["room"][0][0] and ev["room"][0][0].endswith("Gerät oder App"), ev
        assert ev["room"][1] == [2, ["2"], 0, 1] and ev["lit"] == [2, 1, False] and ev["off"] == 0 and ev["tap"] == 2 and ev["above"] == "21:00 bis 21:10, 2 Einträge", ev
        assert len(ev["all"][0]) == 5 and "Warmwasser geladen, 41 auf 50 °C" in ev["all"][0][0] and ev["all"][1][2:] == [1, 1] and ev["all"][2] == "Alle 9 zeigen", ev
        assert ev["last"] == [5, 1] and ev["open"] == [9, "Weniger zeigen"] and ev["over"] <= 0, ev
        assert [x[:5] for x in ev.get("water", ["05:00", "12:00"])] == ["05:00", "12:00"], ev
        assert [x[:5] for x in ev["air"]] == ["09:00", "15:00", "18:00", "23:30"], ev
        tap = r["dg_tap"]
        assert tap[0] == [data["config"]["entities"]["DrehzahlAbluft"]] and not tap[1], tap
        hs = r["hp_sheet"]
        assert hs["open"] and hs["title"] == "Wärmepumpe" and hs["gauges"][:2] == ["DrehzahlKompressor", "LeistungKompressor"], hs
        assert hs["hist"] == 1 and hs["bars"] == 2 and "längster Lauf" in hs["sum"], hs
        assert hs["sub"].startswith("Wärmepumpe kühlt") and hs["tap"] == [data["config"]["entities"]["DrehzahlKompressor"]], hs
        assert tap[2].startswith("Abluft ") and "Fortluft" in tap[2] and "Bypass" in tap[2] and "Filter" in tap[2], tap
        assert r["hp_names"] == [["Kondensator", "Verdampfer"], ["Verdampfer", "Kondensator"]], r["hp_names"]
        assert r["filter_line"].startswith("Filter gewechselt am 3. Dez. 2026"), r["filter_line"]
        assert r["bypass"] == [[True, "Wärmetauscher", "offen"], [False, "Wärmetauscher", "zu"]], r["bypass"]
        sf = r["shower_follow"]
        assert "42 °C" in sf[0] and sf[1] == "30 min bis 50 min", sf
        assert r["recovery"] == [False, "Ø 82 %", "niedrigster Tag 80 %, höchster 84 %", 2], r["recovery"]
        kl = r["key_lock"]
        assert kl["shown"] >= 1 and kl["lit"] == 1 and kl["line"] == "An" and not kl["switch"], kl
        assert r["quiet_home"] == 0, f"{width}: home {r['quiet_home']} {r.get('seen_home')}"
        si = r["simple"]
        assert si.pop("set") == [True, "home", "true", "false"], f"{width}: the simple view from the settings {si}"
        assert not si["before"], f"{width}: the simple view's parts show in the normal view {si}"
        assert si["on"] and si["tabs"] == "none" and not si["unit"] and si["fan"] and si["saved"] is True and si["off"], f"{width}: simple view {si}"
        assert si.get("call") is None or si["call"][:2] == ["number", "set_value"], f"{width}: simple fan level {si}"
        sv = r["savings"]
        assert sv[:2] == [False, "−1 °C"] and sv[2].startswith("−") and sv[3:5] == ["−3 °C", True], f"{width}: savings {sv}"
        assert float(sv[5].lstrip("−").replace(".", "").replace(",", ".")) > float(sv[2].lstrip("−").replace(".", "").replace(",", ".")), f"{width}: savings {sv}"
        assert sv[6:] == ["+1 °C", True], f"{width}: savings warmer {sv}"
        hs = r["house"]
        assert hs and hs[0] is False and hs[1] == "≈ 38 kWh" and "2,5 kWh mehr" in hs[2] and "Ab etwa 15 °C" in hs[2] and "etwa 4.300 kWh" in hs[2], f"{width}: house {hs}"
        assert hs[3] is False and hs[4] == "Geschätzt zwischen KfW 40 und KfW 55" and "10 W/m²" in hs[5] and hs[6], f"{width}: house class {hs}"
        assert hs[7] is False, f"{width}: energy dashboard offered {hs}"
        assert hs[8] is True, f"{width}: living area typed in {hs}"
        assert hs[9] == "9 von 14" and "zwei Wochen" in hs[10], f"{width}: house waiting {hs}"
        assert hs[11] == [False, True, True, False, False, False] and "Wärmeelemente fehlen noch" in hs[12] and "kein Nachweis" in hs[12], f"{width}: house scale {hs}"
        k = r["kiosk"]
        assert k["on"] and ":" in k["time"] and "Lüftung Stufe" in k["line"] and "Außen" in k["sub"] and not k["head"] and not k["home"], f"{width}: kiosk {k}"
        assert k["night"] == [[True, True], [True, True], [False, True], [False, False]], f"{width}: kiosk at night {k}"
        rv = r["review"]
        assert rv["hist"] == [True, True] and rv["mold"] == [1, False] and rv["row"] and rv["went"] == ["settings", True], rv
        assert rv["twice"] == [] and rv["loads"] == 1, rv
        po = r["polish"]
        assert po["warn"] == ["1 Punkt prüfen", "1 Punkt prüfen.", "1 Punkt prüfen."] and po["ok"][1] == "Alles läuft.", f"{width}: one state everywhere {po}"
        assert po["said"] == ["−1,2", "4.177 U/min", "630 ppm", "unavailable", "−3"], f"{width}: values as text {po}"
        assert po["part"] is None or po["part"][:3] == [["switch", "false", True], ["switch", "false", True], ["switch", "true", True]], f"{width}: some rooms on {po}"
        assert len(k["rooms"]) >= 2 and all(n and t.endswith("°") and below for n, t, below in k["rooms"]), f"{width}: kiosk rooms {k}"
        assert ["number", "set_value", "level"] in k["calls"] and any(c[2] == "rod" for c in k["calls"]) and k["normal"], f"{width}: kiosk buttons {k}"
        assert k["qa"] == [["Kochen", "Sauna"], "Schnellaktionen", ["Kochen", "noch 12 min", "+15 min"], ["run_quick_action", {**own, "action": 2}],
                           ["stop_quick_action", own], ["extend_quick_action", {**own, "minutes": 15}], [False, False], True], f"{width}: kiosk quick actions {k}"
        assert k["qaTell"] == [["keine", "flos handy"], True, "mobile_app_flos_handy", False, "mobile_app_altes", True], f"{width}: phone message in the editor {k}"
        assert k["qaHome"] == [["true", "false"], "+15 min", [["extend_quick_action", {**own, "minutes": 15}]], [False, 0]], f"{width}: quick actions {k}"
        assert k["tank"][0].startswith("translateY(") and any(c.isdigit() for c in k["tank"][1]) and k["tank"][2] and k["glow"] in (None, [True, False]), f"{width}: kiosk tank {k}"
        rod = r["rod"]
        assert rod and rod[0] is False and rod[1] == "3,60 kWh" and "2 Starts in 2,4 h" in rod[2] and "davon Boost 42 %" in rod[2], f"{width}: heater {rod}"
        assert rod[3] >= 3 and rod[4] is False and "5 der letzten 7 Tage" in rod[5], f"{width}: heater days {rod}"
        assert rod[6:] == [True, True], f"{width}: data page buttons {rod}"
        sw = r["savings_wait"]
        assert sw[:3] == [False, True, "none"] and sw[3] == "7 von 14 Heiztagen" and "zwei Wochen" in sw[4], f"{width}: savings waiting {sw}"
        assert sw[5:] == [False, True], f"{width}: savings back {sw}"
        hidden, tiles, nxt = r["milestones"]
        assert not hidden and tiles == ["1 t CO₂ gespart", "1.000 kWh Wärme"] and nxt == "Als Nächstes: 5.000 kWh Wärme42 %", f"{width}: milestones {r['milestones']}"
        eo = r["energy_order"]
        assert eo["ids"][:5] == ["e-grid", "e-main", "e-flow-card", "e-units-card", "e-cost"] and eo["ids"][-1] == "e-foot", f"{width}: energy order {eo}"
        assert "e-pair" in eo["ids"] and not {"e-yr-card", "e-mon-card", "e-house-card", "e-ms-card"} & set(eo["ids"]), f"{width}: energy order {eo}"
        assert eo["review"] == ["e-yr-card", "e-mon-card", "e-tr-card", "e-house-card", "e-ms-card", "e-fl-card", "e-ch-card", "e-wl-card", "e-fw-card"], f"{width}: review tab {eo}"
        assert eo["two"] and eo["before"] == [4, False, "Alle 7 zeigen"] and eo["after"] == [7, "Weniger zeigen"], f"{width}: milestones all {eo}"
        ru = r["runs"]
        assert ru["none"] == [False, True, 0] and ru["shown"] == 3 and ru["all"] == 7, f"{width}: hot water log {ru}"
        assert "41°" in ru["list"][0] and "30 min" in ru["list"][0] and ru["list"][1].endswith("kWh") and "6" in ru["sub"] and "5" in ru["hint"], f"{width}: hot water log {ru}"
        assert ru["bars"] == 2 and "12" in ru["tip"] and "20 min" in ru["tip"] and "−2" in ru["note"] and ru["empty"] == [True, True], f"{width}: run profile {ru}"
        tr_ = r["trial"]
        assert tr_["setup"][0] == ["Lüftung", "Warmwasser", "Nachtabsenkung"] and tr_["setup"][1:] == ["Stufe 1", "Stufe 3", "44°"], f"{width}: savings test {tr_}"
        assert tr_["call"] == ["start_savings_test", {"kind": "water", "value": 44}] and "Wochenprogramm" in tr_["block"], f"{width}: savings test {tr_}"
        assert tr_["run"][:2] == [16, 3] and "Stufe 1" in tr_["run"][2], f"{width}: savings test {tr_}"
        assert tr_["paused"] == "Pausiert: der Urlaubsmodus ist an. Weiter ab dem nächsten Mittag ohne Störung.", f"{width}: savings test {tr_}"
        assert tr_["done"][0] == "Stufe 1 spart etwa 0,8 kWh am Tag" and tr_["done"][1] == 6 and tr_["done"][2] == ["Stufe 1 behalten", "Bei Stufe 2 bleiben"], f"{width}: savings test {tr_}"
        assert tr_["unclear"] == ["Kein klarer Unterschied", 3, "8 Tage verlängern"] and tr_["guest"] == [0, True], f"{width}: savings test {tr_}"
        assert tr_["night"] == [True, True, ["start_savings_test", {"kind": "night", "value": 1}], "Mit Nachtabsenkung etwa 0,8 kWh am Tag weniger",
                                ["Nachtabsenkung an", "Nachtabsenkung aus"], ["Ohne", "Mit"]], f"{width}: savings test {tr_}"
        assert tr_["wide"], f"{width}: savings test wider than the page"
        co = r["co2"]
        assert co["own"][0] and co["own"][1:] == [True, True] and co["house"] == ["812 ppm", False, False], f"{width}: CO2 sensor {co}"
        assert co["gone"][0] is None and co["back"], f"{width}: CO2 sensor {co}"
        wy = r["why"]
        assert wy["mold"][0] == "Warum gerade?Der Schimmel-Wächter lüftet eine Stufe höher" and "Danach zurück auf Stufe 2" in wy["mold"][1], f"{width}: why {wy}"
        assert "82 %" in wy["mold"][1] and wy["go"] == ["settings", "true", True], f"{width}: why {wy}"
        assert wy["night"].count("<p>") == 1 and "null" not in wy["night"], f"{width}: why, a value missing {wy}"  # without the level before
        assert wy["schedule"] == "Nach Wochenprogramm bis 22:00" and wy["set"].startswith("Über Home Assistant eingestellt, um "), f"{width}: why {wy}"
        assert "gerade Stufe 3" in wy["auto"][0] and "über deiner Grenze von 1.100 ppm" in wy["auto"][0] and "unter deiner Grenze von 30 %" in wy["auto"][0], f"{width}: why {wy}"
        assert wy["auto"][1] == "vent" and "Sonnenstrom" in wy["water"] and wy["esc"] == 0, f"{width}: why {wy}"
        assert wy["closed"] and wy["cool"][0] and "Tauwasser" in wy["cool"][1], f"{width}: why {wy}"
        fd = r["find"]
        assert fd["shown"] >= 44 and fd["label"][0][0].startswith("Bypass") and ["Daten sichern"] in fd["word"], f"{width}: search {fd}"
        assert ["Luftmenge Stufe 1", "Lüftung"] in fd["two"] and fd["umlaut"] > 0, f"{width}: search {fd}"
        assert any(h[0].startswith("Wetter") for h in fd["admin"]) and not any(h[0].startswith("Wetter") for h in fd["guest"]), f"{width}: search {fd}"
        assert fd["none"] == [0, True, 0] and fd["open"] == ["vent", True] and fd["cleared"] == [True, True], f"{width}: search {fd}"
        assert fd["auto"] in (False, ["auto", "true", True]), f"{width}: search {fd}"
        nw_ = r["news"]
        assert nw_["open"] and nw_["n"] == "Neu: 1 von 42" and nw_["skip"] == "Überspringen", f"{width}: news {nw_}"
        assert nw_["first"] == ["settings", "Schimmel-Wächter"], f"{width}: news first {nw_}"
        assert nw_["second"] == ["settings", "look", "Wand-Tablet", "k-open"], f"{width}: news kiosk {nw_}"
        assert nw_["end"] == [True, "home", ["energy", "review", "rooms", "warm", "mold", "kiosk", "t300", "faults", "bypass", "flow", "changes", "rpcopy", "quick", "snap", "fx", "fwlog",
                                                  "cooldew", "outage", "outdoor", "find", "why", "wlog", "runs", "trial", "trialn", "relief", "accent", "roomcard", "ktank",
                                                  "quickall", "quickcard", "quicktell", "legcheck", "marks", "units", "activity", "pause", "roomrow", "roomsize", "cardmode", "simpleset",
                                                  "fold", "linkq", "report", "resend", "trip"]] \
            and not nw_["again"], f"{width}: news end {nw_}"
        assert nw_["fresh"] == [True, ["warm", "mold", "rooms", "review", "energy", "kiosk", "t300", "faults", "bypass", "flow", "changes",
                                       "rpcopy", "quick", "snap", "fx", "fwlog", "cooldew", "outage", "outdoor", "dknav", "find", "why", "wlog", "runs",
            "trial", "trialn", "relief", "accent", "roomcard", "ktank", "quickall", "quickcard", "quicktell", "legcheck", "marks", "units",
            "unitsw", "activity", "pause", "cmpunits", "roomrow", "roomsize", "cardmode", "co2own", "simpleset", "fold", "linkq", "report", "resend", "trip"]], f"{width}: news for a new user {nw_}"
        assert nw_["view"] == [True, ["Nur das Wichtigste", "Alles zeigen"], 1, True, True], f"{width}: first view {nw_['view']}"
        assert nw_["viewSimple"] == [True, True, True] and nw_["viewAll"] == [True, True, False], f"{width}: first view {nw_}"
        assert nw_["viewShut"] == [True, True, False] and nw_["viewKiosk"] == [True, 0] and nw_["viewOwn"] == [True, 1], f"{width}: first view {nw_}"
        lm = r["limits"]
        assert lm["sensor"] and "heizt seit über 3 h" in (lm["alert"] or "") and lm["sheet"], f"{width}: panel check {lm}"
        assert lm["warm"] and lm["warmTile"] and lm["warmSheet"] and lm["warmGone"], f"{width}: warm at {lm}"
        assert lm["mold"] and (lm["moldAlert"] or "").startswith("Schimmelgefahr ") and lm["moldGo"] == ["settings", True], f"{width}: mould {lm}"
        assert "ist 1 Einstellung anders" in (lm["outage"][0] or "") and "sind 2 Einstellungen anders" in (lm["outage"][1] or ""), f"{width}: outage {lm}"
        assert lm["call"] == ["proxon_control", "set_room_limits", {**own, "room": 0, "min_temp": 18, "max_temp": None}], f"{width}: limits {lm}"
        assert r["reload"] == [0, 1, "b2"], f"{width}: reload after an update {r['reload']}"
        nw = r["whats_new"]
        tour = (nw.pop("tour"), nw.pop("tourSeen"), nw.pop("tourEnd"))
        assert nw == {"open": True, "items": 4, "saved": "2.0", "closed": True, "again": False, "demo": True}, f"{width}: what's new {nw}"
        assert tour[0] and [t for t, _ in tour[1]][:6] == ["home", "home", "home", "home", "energy", "review"] and tour[1][-1][1] == "Anpassen", f"{width}: tour {tour}"
        assert [h for _, h in tour[1]][4:6] == ["Energie", "Rückblick"], f"{width}: tour texts {tour}"
        assert tour[2] == [True, "home", True], f"{width}: tour end {tour}"
        c = r["card"]
        assert [v.endswith("°") for v in c["tiles"][:2]] == [True, True] and len(c["tiles"]) == 3, f"{width}: card values {c}"
        assert c["chip"] != "–" and c["water"].endswith("°") and c["fan"] == 4, f"{width}: card {c}"
        assert c["call"][:2] == ["number", "set_value"] and c["call"][2]["entity_id"] == eid(hass, "number", "Luefterstufe"), f"{width}: {c}"
        assert c["pressed"] == "true" and c["quiet"] == 0, f"{width}: card level / quiet {c}"
        assert c["rows"] == ["Zuluft", "Warmwasser"] and c["smallFan"] == 0 and c["missing"], f"{width}: small card {c}"
        assert c["look"] == "soft" and c["desk"] == ["desk", True, "6px", "#5cc8e8"], f"{width}: card looks {c}"
        assert c["stub"]["size"] == "normal" and c["picker"] == ["proxon-card", "proxon-control-room-card", "proxon-rooms-card", "proxon-water-card", "proxon-energy-card",
                                                                     "proxon-quick-card"], f"{width}: card picker {c}"
        assert c["offers"] == [[True, True, True], [False, False, True]], f"{width}: card editor {c['offers']}"
        md = c["mode"]
        assert md["grid"] == ["auto", "auto"] and md["plain"] and md["n"] == md["options"] > 2 and md["eco"] == [True, True, True], f"{width}: operating mode on the card {md}"
        assert md["call"][:2] == ["select", "select_option"] and md["call"][2] == {"entity_id": eid(hass, "select", "Betriebsart"), "option": md["other"]}, f"{width}: {md}"
        assert md["held"] == [md["other"], False] and md["failed"] == md["was"] and md["quiet"] == 0 and md["wide"] <= 0, f"{width}: operating mode on the card {md}"
        assert md["row"][0] == "Betriebsart" and md["row"][1] not in ("", "–"), f"{width}: operating mode, compact {md}"
        rc = c["room"]
        assert rc["first"] != rc["shown"] and rc["temp"].endswith("°") and rc["quiet"] == 0 and rc["none"] and rc["stub"], f"{width}: room card {rc}"
        assert len(rc["calls"]) == 1 and rc["calls"][0][:2] == ["climate", "set_temperature"], f"{width}: room card sends once {rc}"
        assert rc["rooms"][0] == rc["rooms"][1] > 0 and rc["floor"][0] == rc["floor"][1], f"{width}: all rooms / one floor {rc}"
        el = rc["el"]
        assert el["shows"][:3] == [[False, "off", "false", False], [False, "ready", "true", False], [False, "heating", "true", True]] and el["shows"][3][0], f"{width}: heating panel button {el}"
        assert el["tap"][:2] == ["ready", 1] and el["tap"][2][:2] == ["climate", "set_hvac_mode"] and el["tap"][2][2]["hvac_mode"] == "heat" and el["own"], f"{width}: {el}"
        assert el["held"] == "ready" and el["back"] == ["off", "auto"] and [el["failing"], el["failed"]] == ["ready", "off"], f"{width}: heating panel button {el}"
        assert el["hum"] == [False, "48 %"] and el["without"] == [True, False, True] and el["small"] == [True, True, True, True, 12, True, True, True], f"{width}: room card sizes {el}"
        assert el["edit"] == [["room", "size", "element", "humidity", "name"], [{"room": True, "size": "compact", "element": False}, {"room": True}]], f"{width}: {el}"
        assert rc["lines"] == [rc["rooms"][1], True, True], f"{width}: all rooms as lines {rc}"
        assert rc["roll"][0] == rc["roll"][2] and rc["roll"][1] >= 1 and rc["roll"][3] == 0, f"{width}: rolling figures on a card {rc}"
        wa = rc["water"]
        assert wa["fill"].startswith("translateY(") and wa["heat"] in (None, [True, False]) and wa["quiet"] == 0 and wa["edit"], f"{width}: hot water card {wa}"
        assert wa["first"] != wa["shown"] and len(wa["calls"]) == 1 and wa["calls"][0][:2] == ["number", "set_value"], f"{width}: hot water card sends once {wa}"
        ea = rc["energy"]
        assert ea["name"] == "Strom" and ea["kwh"].endswith(" kWh") and ea["n"] == 7 and ea["now"] == "now" and ea["wide"] <= 0, f"{width}: energy card {ea}"
        assert ea["yesterday"] == "987,6" and ea["full"] == "translateY(0%)" and ea["hot"] == "translateY(75%)" and ea["key"] and ea["empty"] == "–", f"{width}: energy card days {ea}"
        assert ea["quiet"] == 0 and ea["asked"] == 1 and ea["retry"] == 1 and ea["none"], f"{width}: energy card asks once {ea}"
        qc = rc["quick"]
        assert qc["idle"] == [["Kochen", "30 min", "false"], ["Sauna", "", "false"]] and qc["head"] == "Schnellaktionen", f"{width}: quick card {qc}"
        assert qc["run"] == [["Kochen", "noch 12 min", "true"], ["Sauna", "", "false"]] and qc["more"] == [True, False], f"{width}: quick card runs {qc}"
        assert qc["calls"] == [["run_quick_action", {**own, "action": 2}], ["stop_quick_action", own], ["extend_quick_action", {**own, "minutes": 15}]], f"{width}: quick card {qc}"
        assert qc["once"] == 1 and qc["quiet"] == 0 and qc["open"] == ["läuft", False] and qc["wide"] <= 0, f"{width}: quick card {qc}"
        assert qc["one"] == [["Sauna", "", "false"]] and qc["oneCall"] == ["run_quick_action", {**own, "action": 2}], f"{width}: quick card with one action {qc}"
        assert "nicht mehr" in qc["gone"] and "Keine Verbindung" in qc["off"] and qc["edit"] == [["b2"], False, ["Kochen", "Sauna"]], f"{width}: quick card {qc}"
        un = c["units"]
        assert un["names"] == ["Proxon", "Einliegerwohnung", "Proxon"] and un["paths"] == ["proxon", "proxon-einliegerwohnung"], f"{width}: cards of two units {un}"
        assert un["call"] == ["run_quick_action", {"config_entry_id": "two", "action": 1}] and un["gone"], f"{width}: a card's actions mean its unit {un}"
        assert un["edit"] == [[None, ["Anlage", "one", ["Proxon", "Einliegerwohnung"]]]] * 2, f"{width}: the unit in the card editors {un}"
        pu = r["units"]
        assert pu["one"] == [True, "proxon_control_layout"], f"{width}: one unit looks as before {pu}"
        assert pu["two"] == [False, "Einliegerwohnung", "proxon_control_layout_two", "Bad", "Bad"], f"{width}: the second unit's page {pu}"
        cu = r["compare"]
        assert cu["shown"] and cu["wide"] and cu["say"] and "Proxon zählt erst seit" in cu["hint"], f"{width}: units compared {cu}"
        assert [x[:4] for x in cu["rows"]] == [["Proxon", "240", "40,0", "2,0"], ["Einliegerwohnung", "120", "40,0", "4,0"], ["Zusammen", "360", "80,0", "2,7"]], f"{width}: {cu}"
        assert cu["trip"] == ["true,true,true", "Startet zur Abreise und endet vor der Rückkehr von selbst.", "turn_on,0", True, "turn_on,0,turn_off,0",
                              "false,false,false", "Bitte Abreise und Rückkehr eintragen.", True, True, True, "turn_off,1", True], f"{width}: holiday {cu['trip']}"
        off = ["off", "nur beim Heizen, nicht beim Abtauen"]
        assert cu["superheat"] == [["ok", "schwankt im Betrieb"], ["warn", "seit über 30 min weit vom Soll"], ["ok", ""], off, off], f"{width}: {cu['superheat']}"
        assert cu["ice"] == [[None, "ok"], ["Verdampfer des T300 seit 31 min unter seiner Abtau-Grenze von −15 °C, er könnte vereisen", "warn"], [None, "ok"]], f"{width}: {cu['ice']}"
        ps = r["pause"]
        assert ps["off"] and ps["open"] == [False, "Automatiken pausiert"] and ps["until"].startswith("Automatiken pausiert bis "), f"{width}: pause {ps}"
        assert ps["sent"][0][:2] == ["switch", "turn_off"] and ps["sent"][1][2]["minutes"] == 120 and ps["sent"][2][2]["until"].endswith(" 06:00:00"), f"{width}: pause {ps}"
        assert "until" not in ps["sent"][3][2] and ps["card"] == [True, False, False, "Pausiert"], f"{width}: pause {ps}"
        sw = pu["sw"]
        assert sw["open"] and [x.split("|")[0] for x in sw["ok"]] == ["Proxon", "Einliegerwohnung"], f"{width}: the choice of units {sw}"
        assert [x.split("|")[2] for x in sw["ok"]] == ["", "page"] and sw["fault"].split("|")[1] == "Störung", f"{width}: the units' states {sw}"
        assert sw["ok"][1].split("|")[1] == ("Alles in Ordnung" if not sw["own"] else "1 Punkt prüfen" if sw["own"] == 1 else f"{sw['own']} Punkte prüfen"), f"{width}: {sw}"
        assert sw["gone"].split("|")[1] == "keine Verbindung" and sw["kept"] == ["two", sw["al"]], f"{width}: this page's own state stays {sw}"
        assert sw["stay"] == 0 and sw["went"] == ["/proxon", "told"], f"{width}: a tap opens the unit's page {sw}"
        assert all(all(f[1:]) for f in pu["fits"]), f"{width}: a long unit name in the head {pu['fits']}"
        assert pu["sent"][0][2] == {"config_entry_id": "two"} and pu["sent"][1][2] == {"value": 1}, f"{width}: the page's actions mean its unit {pu}"
        mo = r["month"]
        assert mo["enabled"] and mo["slides"] == 7 and re.search(r"\d{4}$", mo["title"]) and "von" in mo["since"] and "{" not in mo["since"], f"{width}: month in review {mo}"
        assert mo["head"].startswith("Dein ") and "Monatsrückblick" in mo["cover"], f"{width}: month cards {mo}"
        yr = r["year"]
        assert yr["pdf"] == ["%PDF-1.4", True, 7, 7], f"{width}: the cards as a PDF {yr.get('pdf')}"
        assert yr["enabled"] and yr["slides"] == 7 and yr["dots"] == 7 and yr["quiet"] == 0, f"{width}: year in review {yr}"
        assert r["quiet_energy"] == 0, f"{width}: energy {r['quiet_energy']} {r.get('seen_energy')}"
        assert r["quiet_update"] == 0, f"{width}: {r['quiet_update']} {r.get('seen')} changes in the settings on an update without new values"
        av = r["auto_view"]
        assert av["groups"] == ["Automatiken pausieren", "Warmwasser", "Heizen & Kühlen"] and av["showerInWater"] and not av["showerInAuto"], av
        assert av["autos"][5] == "legcheck", av
        assert av["autos"][:5] == ["boost", "solar", "price", "legsun", "legplan"] and av["autos"].index("legplan") < av["autos"].index("heatlock") and "shower" not in av["autos"], av
        assert av["jump"] and av["opened"] == "true" and av["page"], av
        assert "von" not in av["summary"] and av["summary"], av
        assert av["tags"] == 0 and av["switches"] == len(av["autos"]), av
        assert r["targets"] and not any(x.endswith(",0°") for x in r["targets"]), r["targets"]
        assert r["diagram_clip"] == "hidden", r["diagram_clip"]  # cropped everywhere (the air paths end at the picture's edge)
        dh = r["dg_hover"]
        assert dh[0] is False and dh[1] is True and dh[2] == dh[3] == 48 and dh[4] is False, dh
        assert r["diagram_box"] == ("140 104 480 214" if width == "phone" else "100 96 560 248"), r["diagram_box"]
        lp = r["look_page"]
        assert lp["page"] and lp["desk"] and lp["tilesHidden"] and lp["tiles"] and lp["pressed"] == "tiles", lp
        assert lp["sent"] and lp["sent"][0]["look"] == "desk" and lp["reverted"] and lp["back"], lp
        rs = r["rooms_small"]
        assert rs["sent"] == ["compact"] and rs["pressed"] == "compact" and rs["rows"] == [True, True] and rs["back"], f"{width}: {rs}"
        for look in ("soft", "desk", "tiles"):
            one = rs[look]
            assert one["n"] and one["high"] <= 76 and one["wide"] <= 0 and one["keys"] and one["free"] and one["page"] <= 0, f"{width} {look}: {one}"
        to = r["tiles_opts"]
        assert to["display"] == "grid" and to["width"] == "212px" and to["accent"] == "#1f6fb2" and to["overflow"] <= 0, to
        assert "Duschen bei 38 °C" in to["shower"], to
        cmp = r["energy_cmp"]
        assert cmp["pressed"] == "true" and "+40 % (+1,00\xa0€) gegenüber Vorwoche" in cmp["sub"] and cmp["marks"] == 2, cmp
        assert cmp["head"] == ["", "Summe", "Ø Tag", "Min.", "Max."] and cmp["total"] == ["Gesamt", "14,0", "2,00", "0,00 Mi", "10,0 Mo"], cmp
        assert r["energy_cmp_off"] == [0, False], r["energy_cmp_off"]
        assert r["shower_card"] == ["Duschvorrat", "0 min", "Mehr"], f"{width}: {r['shower_card']}"
        assert r["shower_calls"] == [["number", "set_value", {"entity_id": r["shower_ids"][0], "value": 35}]], r["shower_calls"]
        assert r["temp_card"] == ["Soll", "34°", "Wärmer"], f"{width}: {r['temp_card']}"
        esc = r["escaped"]
        assert esc["found"] == [0, 0, 0] and esc["img"] == 0 and esc["xss"] == 0, f"{width}: markup from an entity name ran {esc}"
        tl = r["tiles"]
        assert tl["on"] and tl["hero"] == "Filter wechseln."  # the test unit: filter change in 5 days and tl["heroShown"] == "grid" and tl["font"], f"{width}: tile wall {tl}"
        assert tl["unit"] == "grid" and tl["picture"] == "block" and tl["tint"].startswith("color-mix"), f"{width}: {tl}"
        assert tl["before"] == [False, "none"] and tl["opened"] == [True, "block", True] and tl["details"], f"{width}: tap opens {tl}"
        assert tl["closed"] == [False, True], f"{width}: a second tap closes the tile again {tl}"
        assert tl["overflow"] <= 0, f"{width}: the tile wall runs out sideways {tl}"
        assert r["tilt"] == ["", True, True, "", ""], f"{width}: tiles and buttons under the mouse {r['tilt']}"
        ed = r["edit"]
        assert ed["before"] == [True, False, False] and ed["editing"] == [True, True, 9] and not ed["sheet"], f"{width}: edit mode {ed}"
        assert ed["collapsed"] == [True, False], f"{width}: a hidden section shrinks to its bar while editing {ed}"
        a = ed["after"]
        assert not a["water"] and not a["room"] and a["roomsFirst"], f"{width}: edit mode {ed}"
        assert a["chart"] and a["saved"]["rooms"][0] not in a["chart"], f"{width}: a hidden room is in the rooms chart {a}"
        # the rooms come first until the user moves a section: nothing to move up
        assert a["saved"]["order"] == ["unit", "water", "rooms"], a
        assert a["saved"]["moved"] is False and a["saved"]["hide"] == ["water"] and len(a["saved"]["rooms"]) == 1, a
        m = a["more"]
        assert m["fav"] == [m["favKey"]] and m["favsShown"], f"{width}: a favourite value at the top {m}"
        assert m["lastOff"] and m["moved"] and m["movedLastOff"], f"{width}: a room one place on {m}"
        assert m["banner"] == "v-energy" and m["rbanner"] == "v-review" and not m["cost"] and m["energy"] == ["cost"], f"{width}: energy tab edit mode {m}"
        assert ed["reset"] == [True, True, False], f"{width}: reset shows everything again, the rooms first {ed}"
        ux = r["ux"]
        assert ux["outChip"] and ux["alert"] and "Hochdruck" in ux["alert"][0] and ux["noAlert"], f"{width}: notices {ux}"
        assert ux["toast"] and ux["undo"], f"{width}: allowing the heating rod says so, with undo {ux}"
        assert ux["line"] == (width == "phone") and ux["tiles"] == (width != "phone"), f"{width}: the T300 in one line on a phone {ux}"
        keep = r["sheet_keep"]
        assert keep[0] and abs(keep[1] - keep[2]) <= 1, f"{width}: closing a sheet moved the page {keep}"
        if width == "phone":
            assert r["sheet_pull"] == [True, True], f"phone: a long sheet pulled down at its top stays open {r['sheet_pull']}"
        t3 = r["t3"]
        assert t3["rodShown"] and t3["rodCalls"] and t3["rodCalls"][0][0] == "switch" and t3["rodCalls"][0][2] and not t3["rodSheet"], f"{width}: heating rod switch {t3}"
        assert len(t3["tiles"]) >= 3 and all(v and v != "–" for v in t3["tiles"]) and "U/min" in t3["fan"], f"{width}: T300 tiles and fan {t3}"
        assert t3["shown"] and t3["title"] == "Warmwasser-Wärmepumpe (T300)" and t3["sub"], f"{width}: T300 sheet {t3}"
        assert len(t3["vals"]) >= 6 and all(v != "–" for v in t3["vals"]), f"{width}: the T300's values in the drawing {t3}"
        assert t3["linkFailed"] == ["1 Abfrage blieb ganz ohne Antwort.", True, "12 Abfragen blieben ganz ohne Antwort.", True], f"{width}: {t3['linkFailed']}"
        assert t3["link"][0][1:3] == [True, 0] and t3["link"][1][:3] == ["12 von 5.700, gut", True, 0], f"{width}: requests sent again {t3['link']}"
        assert t3["link"][2][:3] == ["120 von 5.700, erhöht", False, 0] and t3["link"][3][:3] == ["900 von 5.700, zu viele", False, 3], f"{width}: requests sent again {t3['link']}"
        assert t3["linkOff"] == ["ausgeschaltet", True, False, True], f"{width}: sending again switched off {t3['linkOff']}"
        rv = r["checked"]
        assert rv["room"] == [rv["room0"] + .5, rv["room0"]] and rv["roomSame"] == [], f"{width}: a room up and quickly back {rv}"
        assert len(rv["water"]) == 2 and rv["water"][1] == rv["water0"] != rv["water"][0], f"{width}: hot water up and quickly back {rv}"
        assert rv["level"] == [rv["lv"][1], rv["lv"][0]], f"{width}: a level and quickly back {rv}"
        assert rv["rod"] == [["turn_on", "turn_off"], False], f"{width}: the heating rod's undo at once {rv}"
        assert isinstance(rv["noCharge"], list) and not rv["noCharge"][1], f"{width}: the page without the tank's charge {rv}"
        assert rv["zone"] == "2026-11-30T10:00:00.000Z" and rv["again"] == [1, 2, True], f"{width}: statistics {rv}"
        rp = t3["report"]
        for line in ("Proxon Control 9.9.9, Home Assistant 2026.12.3", "Wiederholte Anfragen (24 h): 12 von 5.700, gut", "Störungen: fault_2 0x0010",
                     f"{rp['when']}, 24 min, Anlage, Code 0:49 0x0004", "Hinweise:", "Gesundheitscheck:"):
            assert line in rp["text"], f"{width}: report without {line}: {rp['text']}"
        assert rp["text"].count("Letzte Störung: 30. Dez. 2026") == 1 and "0:50" not in rp["text"], f"{width}: last fault in the report {rp['text']}"
        assert "Verbindung: " in rp["text"] and rp["text"].count("Raum ") >= 2, f"{width}: report {rp['text']}"
        assert rp["n"] and rp["names"] == [] and "Haus Muster" not in rp["text"], f"{width}: names in the report {rp}"
        assert rp["before"] and rp["shown"] and rp["old"] and rp["left"] == 0 and rp["wide"], f"{width}: report {rp}"
        assert [x[:15] for x in rp["said"]] == ["Bericht kopiert", "Bericht kopiert", "Kopieren ging h"], f"{width}: report {rp['said']}"
        assert "viele Anfragen wiederholt" in t3["link"][3][3] and t3["linkWide"], f"{width}: requests sent again {t3['link']}"
        assert t3["conn"] and t3["conn"][0][0] == "Verbindungsweg" and all(v for _, v in t3["conn"]), f"{width}: connection section {t3}"
        for sec, s in r["settings"].items():
            assert s["shown"] and s["rows"], f"{width}/{sec}: the section is empty"
            assert s["overflow"] <= 0 and s["rows_out"] == 0, f"{width}/{sec}: runs out sideways: {s}"
            assert s["items_out"] == 0, f"{width}/{sec}: the list is wider than its column: {s}"
