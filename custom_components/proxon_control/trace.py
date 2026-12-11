"""A recording of the unit's state changes, for the diagnostics download (no Home Assistant imports).

A row is written whenever one of the switching values changes (compressor on/off, 4-way valve, status words, valves, bypass,
operating level, the hour counters for defrosting and preheating) - each row with the temperatures, pressure and fan speeds
of that moment. It is meant to find out how a unit defrosts: the unit has no data point for it, only a counter of defrost
hours, so the rows around a step of that counter show what changes then. Kept across restarts (see the coordinator).
"""
from __future__ import annotations

from collections import deque
from datetime import datetime
from typing import Any

# values whose change writes a row (the compressor and fans only as on/off)
SWITCHING = (
    "DrehzahlKompressor", "Kuehlbetrieb4Wegeventil", "StatusKompressor", "StatusVentilatoren", "VentilHeizung",
    "VentilKuehlung", "VentilVorwaerme", "Magnetventil", "Bypass", "Erdwaerme", "IstLuefterstufe", "Betriebsart",
    "StundenAbtauen", "StundenVorwaerme", "StundenKompressorHeizen", "Pruefwert_DP0_26", "Pruefwert_DP0_47",
    "T300RelaisKompressor", "T300RelaisHeizstab",
)
ON_OFF = {"DrehzahlKompressor"}
# what each row says about the moment besides
CONTEXT = (
    "T3Frischluft", "T7Abluft", "T1Zuluft", "T12VorKondensator", "T4Fortluft", "T13Kompressor", "T14Sauggas", "T11Sauggas", "T6Verdampfer", "AbtauDruck", "AbtauSchwelle",
    "DruckVerdampfer", "DrehzahlZuluft", "DrehzahlAbluft", "LeistungKompressor", "KompressorLeistung", "LuftfeuchteRel",
)
MAX_ROWS = 4000  # several cold days with frequent switching


class ChangeTrace:
    def __init__(self, max_rows: int = MAX_ROWS) -> None:
        self.rows: deque[dict[str, Any]] = deque(maxlen=max_rows)
        self._last: tuple | None = None

    @staticmethod
    def _signature(values: dict) -> tuple:
        out = []
        for key in SWITCHING:
            v = values.get(key)
            if key in ON_OFF and isinstance(v, (int, float)):
                v = v > 0
            out.append(v)
        return tuple(out)

    def update(self, values: dict, now: datetime) -> bool:
        """Write a row if a switching value changed since the last reading. Returns whether one was written."""
        sig = self._signature(values)
        if sig == self._last:
            return False
        self._last = sig
        row: dict[str, Any] = {"t": now.isoformat(timespec="seconds")}
        for key in (*SWITCHING, *CONTEXT):
            if key in values:
                row[key] = values[key]
        self.rows.append(row)
        return True

    def load(self, rows: Any) -> None:
        if isinstance(rows, list):
            self.rows.extend(r for r in rows if isinstance(r, dict) and "t" in r)

    def dump(self) -> list[dict[str, Any]]:
        return list(self.rows)
