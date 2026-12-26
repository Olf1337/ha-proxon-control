"""Tells whether the unit ended the boost ventilation after its own duration or somebody switched it off (no Home Assistant
imports), so that party mode and quick actions only start it again in the first case."""
from __future__ import annotations

from datetime import datetime, timedelta

BOOST, BOOST_REST, BOOST_FOR = "Intensivlueftung", "IntensivlueftungsRestDauer", "IntensivlueftungsDauer"
MARGIN = timedelta(minutes=2)  # off this close to its expected end: its time was over


class BoostTimer:
    def __init__(self) -> None:
        self._rest: float | None = None  # the remaining minutes as last reported, and when it ends by them
        self._end: datetime | None = None

    def reset(self) -> None:
        self._rest = self._end = None

    def update(self, data: dict, now: datetime) -> str | None:
        """None while the boost runs, else why it is off: "over", "by_hand", or "unknown" (never seen running)."""
        if data.get(BOOST):
            rest = data.get(BOOST_REST)
            if isinstance(rest, (int, float)) and rest > 0 and rest != self._rest:
                self._rest, self._end = rest, now + timedelta(minutes=float(rest))
            elif self._end is None and isinstance(whole := data.get(BOOST_FOR), (int, float)) and whole > 0:
                self._end = now + timedelta(minutes=float(whole))  # the remaining time isn't reported (yet): the whole duration
            return None
        end = self._end
        self.reset()
        return "unknown" if end is None else "by_hand" if now < end - MARGIN else "over"
