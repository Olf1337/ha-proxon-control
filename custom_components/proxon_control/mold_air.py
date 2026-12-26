"""Mould watch in ECO Comfort: the unit chooses the ventilation level itself there, so instead of one level more the boost
ventilation airs the house in short bursts. No Home Assistant imports.

While a room is at risk: RUN minutes of boost, a burst at most every EVERY, only between DAY_FROM and DAY_TO o'clock (the boost is loud).
A burst ends early when no room is at risk any more or the operating mode changes. Switched off by somebody during a burst:
no more that day. A boost that party mode or a quick action needs meanwhile is left to them.
"""
from __future__ import annotations

from datetime import datetime, timedelta

RUN = timedelta(minutes=15)
EVERY = timedelta(hours=1)
DAY_FROM, DAY_TO = 7, 22
MARGIN = timedelta(minutes=2)  # off this close to the expected end: its time was over, nobody switched it off


class MoldAir:
    def __init__(self) -> None:
        self.started: datetime | None = None  # the burst running now
        self.next_at: datetime | None = None  # not before
        self._seen = False  # the unit has reported the burst's boost as on

    @property
    def until(self) -> datetime | None:
        return self.started + RUN if self.started else None

    def update(self, now: datetime, *, risk: bool, eco: bool, boost: bool, taken: bool, duration: float | None) -> bool | None:
        """Whether to switch the boost on (True) or off (False) now, None = leave it. `now` is local time, `taken`: party mode or
        a quick action uses the boost, `duration`: the unit's own boost duration in minutes."""
        if self.started is not None:
            ran = now - self.started
            if taken:
                self.started = None
                return None
            self._seen = self._seen or boost
            if not boost:
                if not self._seen and ran < MARGIN:
                    return None  # a reading from before the boost came on
                own = min(RUN, timedelta(minutes=duration)) if duration else RUN
                if self._seen and eco and ran < own - MARGIN:  # switched off by somebody
                    self.next_at = (now + timedelta(days=1)).replace(hour=DAY_FROM, minute=0, second=0, microsecond=0)
                self.started = None
                return None
            if risk and eco and ran < RUN:
                return None
            self.started = None
            return False
        if not risk or not eco or boost or taken or (self.next_at is not None and now < self.next_at):
            return None
        if now.hour < DAY_FROM or now.hour * 60 + now.minute + RUN.total_seconds() / 60 > DAY_TO * 60:
            return None
        self.started, self.next_at, self._seen = now, now + EVERY, False
        return True
