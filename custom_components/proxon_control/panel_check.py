"""A room's heating panel that heats without effect: released, the room too cold, but the room doesn't get warmer for hours
(a broken panel, its fuse or relay, or a panel too weak for the room). No Home Assistant imports.

A room counts while its panel heats (released and the room too cold) and no window is open. Its temperature at the start is
kept; once it is RISE warmer the panel works and the count starts over from there. Still not RISE warmer after CHECK: flagged,
until it gets warmer or stops heating. A restart starts every room over.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from .registers import ROOM_COUNT, room_heating

CHECK = timedelta(hours=3)
RISE = 0.2  # K


@dataclass
class PanelRun:
    since: datetime
    start: float


class PanelCheck:
    def __init__(self) -> None:
        self.rooms: dict[int, PanelRun] = {}

    def update(self, values: dict, now: datetime, windows_open: set[int]) -> dict[str, float]:
        out: dict[str, float] = {}
        for n in range(ROOM_COUNT):
            temp = values.get(f"NBE{n}Temperatur")
            if not isinstance(temp, (int, float)) or f"NBE{n}PTC" not in values:
                continue
            temp = float(temp)
            if not room_heating(values, n) or n in windows_open:
                self.rooms.pop(n, None)
            else:
                run = self.rooms.get(n)
                if run is None or temp - run.start >= RISE:
                    self.rooms[n] = PanelRun(now, temp)  # starts, or it got warmer: the panel works, counted again from here
                elif temp < run.start:
                    run.start = temp  # colder still: measured from the lowest point
            out[f"NBE{n}HeiztNicht"] = 1.0 if self.stuck(n, now) else 0.0
        return out

    def stuck(self, n: int, now: datetime) -> bool:
        run = self.rooms.get(n)
        return run is not None and now - run.since >= CHECK

    def details(self, n: int) -> dict:
        run = self.rooms.get(n)
        return {"heating_since": run.since.isoformat(), "temperature_then": round(run.start, 1)} if run else {}
