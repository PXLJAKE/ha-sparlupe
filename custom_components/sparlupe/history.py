"""Hourly values of the last year from the long-term statistics.

Read once in full, afterwards only the newest hours. One statistic is read at
a time and packed into a plain number array, so a Raspberry Pi with many
sensors does not have to hold a year of database rows in memory.
"""

from __future__ import annotations

from array import array
from collections.abc import Iterable
from datetime import UTC, datetime
import math

from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.statistics import statistics_during_period
from homeassistant.core import HomeAssistant

from .const import YEAR_HOURS

# Hours that are read again on every update, in case values arrived late.
OVERLAP_HOURS = 48


class History:
    """Hourly average watts per statistic."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Start with an empty cache."""
        self.hass = hass
        self.first_hour = 0
        self._cache: dict[str, array[float]] = {}

    async def async_update(self, now: datetime, statistic_ids: Iterable[str]) -> None:
        """Load the last year for the given statistics, forget all others."""
        wanted = sorted(set(statistic_ids))
        first = int(now.timestamp()) // 3600 - YEAR_HOURS
        shift = first - self.first_hour if self._cache else 0
        cache: dict[str, array[float]] = {}
        for statistic_id in wanted:
            old = self._cache.get(statistic_id)
            if old is None or not 0 <= shift < YEAR_HOURS:
                values, begin = array("d", [math.nan]) * YEAR_HOURS, 0
            else:
                values = old[shift:] + array("d", [math.nan]) * shift
                begin = max(0, YEAR_HOURS - shift - OVERLAP_HOURS)
            await get_instance(self.hass).async_add_executor_job(
                self._read, statistic_id, first, begin, values
            )
            cache[statistic_id] = values
        self._cache = cache
        self.first_hour = first

    def _read(self, statistic_id: str, first: int, begin: int, values: array[float]) -> None:
        rows = statistics_during_period(
            self.hass,
            datetime.fromtimestamp((first + begin) * 3600, UTC),
            datetime.fromtimestamp((first + YEAR_HOURS) * 3600, UTC),
            {statistic_id},
            "hour",
            {"power": "W", "energy": "kWh"},
            {"mean", "change"},
        ).get(statistic_id, [])
        previous: int | None = None
        for row in rows:
            hour = int(row["start"]) // 3600
            index = hour - first
            if not 0 <= index < YEAR_HOURS:
                continue
            mean, change = row.get("mean"), row.get("change")
            if mean is not None:
                values[index] = mean
            elif change is not None and previous == hour - 1:
                # After a gap the first change contains all missing hours, so
                # it is left out. The same goes for a meter that starts anew.
                values[index] = max(0.0, change * 1000)
            previous = hour

    def series(self, statistic_id: str) -> list[float]:
        """One value per hour, ``nan`` where nothing was measured."""
        values = self._cache.get(statistic_id)
        return list(values) if values is not None else [math.nan] * YEAR_HOURS
