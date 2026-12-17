"""When a room below its target will probably be warm, like "hot water full at". No Home Assistant imports.

While a room is below its target and getting warmer, the rise of the last WINDOW (a straight line through the readings,
at least MIN_SPAN of them and MIN_RISE warmer) gives the time. Until it rises measurably, a room whose heating panel heats
uses the rate learned from its own earlier warm-ups (a warm-up: from at least LEARN_GAP below the target until there).
Shown only up to MAX_AHEAD; nothing while the room is at its target or doesn't get warmer.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from .registers import ROOM_COUNT, room_heating, room_target

WINDOW = timedelta(minutes=60)
MIN_SPAN = timedelta(minutes=20)
MIN_RISE = 0.1  # K
AT_TARGET = 0.1  # K below the target counts as there
LEARN_GAP = 0.5  # K
MAX_AHEAD = timedelta(hours=8)
RATE_LIMITS = (0.05, 5.0)  # K an hour


@dataclass
class RoomRise:
    seen: list[tuple[datetime, float]] = field(default_factory=list)
    start: tuple[datetime, float] | None = None  # a warm-up: from when, at which temperature
    rate: float | None = None  # K an hour, measured now


def _slope(seen: list[tuple[datetime, float]]) -> float | None:
    """K an hour of a straight line through the readings."""
    if len(seen) < 3:
        return None
    t0 = seen[0][0]
    xs = [(t - t0).total_seconds() / 3600 for t, _ in seen]
    ys = [v for _, v in seen]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / den if den else None


class RoomEta:
    def __init__(self) -> None:
        self.rooms: dict[int, RoomRise] = {}
        self.learned: dict[int, float] = {}  # K an hour, from this room's own warm-ups

    def update(self, values: dict, now: datetime) -> dict[str, datetime | None]:
        out: dict[str, datetime | None] = {}
        for n in range(ROOM_COUNT):
            temp, target = values.get(f"NBE{n}Temperatur"), room_target(values, n)
            if not isinstance(temp, (int, float)) or not isinstance(target, (int, float)):
                continue
            temp, target = float(temp), float(target)
            r = self.rooms.setdefault(n, RoomRise())
            r.seen = [(t, v) for t, v in r.seen if now - t <= WINDOW] + [(now, temp)]
            gap = target - temp
            if gap <= AT_TARGET:  # there: a warm-up from far enough below teaches this room's rate
                if r.start is not None and r.start[1] <= target - LEARN_GAP:
                    hours = (now - r.start[0]).total_seconds() / 3600
                    if hours > 0:
                        rate = min(max((temp - r.start[1]) / hours, RATE_LIMITS[0]), RATE_LIMITS[1])
                        old = self.learned.get(n)
                        self.learned[n] = round(rate if old is None else 0.7 * old + 0.3 * rate, 3)
                r.start, r.rate = None, None
                out[f"NBE{n}WarmUm"] = None
                continue
            if r.start is None or temp < r.start[1]:
                r.start = (now, temp)  # below the target: counted from the lowest point
            span = now - r.seen[0][0]
            slope = _slope(r.seen) if span >= MIN_SPAN else None
            rising = slope is not None and slope > 0 and r.seen[-1][1] - min(v for _, v in r.seen) >= MIN_RISE
            r.rate = slope if rising else None
            per_hour = r.rate if r.rate is not None else (self.learned.get(n) if room_heating(values, n) else None)
            ahead = timedelta(hours=gap / per_hour) if per_hour else None
            out[f"NBE{n}WarmUm"] = now + ahead if ahead is not None and ahead <= MAX_AHEAD else None
        return out

    def details(self, n: int) -> dict:
        r = self.rooms.get(n)
        return {"rise_per_hour": None if not r or r.rate is None else round(r.rate, 2), "learned_per_hour": self.learned.get(n)}

    def dump(self) -> dict:
        return {str(n): v for n, v in self.learned.items()}

    def load(self, data: object) -> None:
        if isinstance(data, dict):
            self.learned = {int(k): float(v) for k, v in data.items()
                            if str(k).isdigit() and isinstance(v, (int, float)) and RATE_LIMITS[0] <= v <= RATE_LIMITS[1]}
