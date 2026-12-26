"""All calculations of Sparlupe, without any Home Assistant dependency.

Every series is a list of hourly average watts for the last year, oldest hour
first. Hours without a measurement are ``nan`` and are never counted as 0 W.

The robust daily profile (outliers clipped with the median absolute deviation,
recent days weigh more, light smoothing) follows the load forecast of SunCore
(https://github.com/PXLJAKE/SunCore, Apache-2.0).
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime, tzinfo
import math
from statistics import fmean, median

from .const import KIND_SOMETIMES

NAN = math.nan
MAD_TO_SIGMA = 1.4826
OUTLIER_Z = 3.0
HALF_LIFE_DAYS = 21.0
WINDOW_HOURS = 4
RECENT_DAYS = 14
# Hours that must be known before the simulation is compared with the meter.
MIN_CHECK_HOURS = 14 * 24

type Series = list[float]


@dataclass(slots=True)
class Clock:
    """Local hour, month and day number for every hour of the year."""

    hour: list[int]
    month: list[int]
    day: list[int]
    yearday: list[int]

    @classmethod
    def build(cls, first_hour: int, hours: int, tz: tzinfo) -> Clock:
        """Work out the local time of ``hours`` hours from a Unix time in hours."""
        moments = [datetime.fromtimestamp((first_hour + i) * 3600, tz) for i in range(hours)]
        return cls(
            hour=[m.hour for m in moments],
            month=[m.month for m in moments],
            day=[m.toordinal() for m in moments],
            yearday=[m.timetuple().tm_yday for m in moments],
        )


def not_negative(value: float) -> float:
    """At least 0. Unlike ``max(0, value)`` this keeps an unknown value unknown."""
    return 0.0 if value < 0 else value


def known(values: Sequence[float]) -> list[float]:
    """Only the measured values."""
    return [v for v in values if not math.isnan(v)]


def clip_outliers(values: Sequence[float], floor: float = 20.0) -> list[float]:
    """Pull extreme values back to three robust standard deviations."""
    if len(values) < 3:
        return list(values)
    center = median(values)
    spread = MAD_TO_SIGMA * median([abs(v - center) for v in values])
    limit = OUTLIER_Z * max(spread, floor, 0.1 * abs(center))
    return [min(center + limit, max(center - limit, v)) for v in values]


def day_profile(series: Series, clock: Clock) -> list[float]:
    """Typical watts for each hour of the day, recent days weigh more."""
    slots: list[list[tuple[float, float]]] = [[] for _ in range(24)]
    last_day = clock.day[-1]
    for value, hour, day in zip(series, clock.hour, clock.day, strict=True):
        if not math.isnan(value):
            slots[hour].append((value, 0.5 ** ((last_day - day) / HALF_LIFE_DAYS)))
    raw: list[float] = []
    for samples in slots:
        if not samples:
            raw.append(NAN)
            continue
        clipped = clip_outliers([v for v, _ in samples])
        total = sum(w for _, w in samples)
        if total <= 0:
            raw.append(fmean(clipped))
            continue
        raw.append(sum(v * w for v, (_, w) in zip(clipped, samples, strict=True)) / total)
    measured = known(raw)
    if not measured:
        return raw
    level = fmean(measured)
    filled = [level if math.isnan(v) else v for v in raw]
    return [0.25 * filled[i - 1] + 0.5 * filled[i] + 0.25 * filled[(i + 1) % 24] for i in range(24)]


def quiet_hours(profile: Sequence[float]) -> list[int]:
    """The four quietest hours in a row, also across midnight."""
    start = min(range(24), key=lambda s: sum(profile[(s + i) % 24] for i in range(WINDOW_HOURS)))
    return [(start + i) % 24 for i in range(WINDOW_HOURS)]


@dataclass(slots=True)
class BaseLoad:
    """The part of the consumption that runs day and night."""

    current: float
    """Median of the last two weeks in watts."""
    year: float
    """Median of all nights in watts."""
    kwh_year: float
    hours: list[int]
    nights: int
    trend: list[tuple[int, float]] = field(default_factory=list)
    """``(first day of the week as ordinal, median watts)``."""


def base_load(series: Series, clock: Clock) -> BaseLoad | None:
    """The always-on load: average of the quietest hours of each day, then the median.

    The average over four hours contains the breaks of refrigerators in the
    right proportion. The lowest single values would only catch the moments
    in which several of them pause.
    """
    profile = day_profile(series, clock)
    if not known(profile):
        return None
    hours = quiet_hours(profile)
    wanted = set(hours)
    nights: dict[int, list[float]] = defaultdict(list)
    for value, hour, day in zip(series, clock.hour, clock.day, strict=True):
        if hour in wanted and not math.isnan(value):
            # A window across midnight belongs to the day it started on.
            nights[day - 1 if hour < hours[0] else day].append(value)
    levels = {d: fmean(v) for d, v in nights.items() if len(v) >= WINDOW_HOURS - 1}
    if not levels:
        return None
    last = max(levels)
    recent = [v for d, v in levels.items() if d > last - RECENT_DAYS]
    months: dict[int, list[float]] = defaultdict(list)
    weeks: dict[int, list[float]] = defaultdict(list)
    for d, v in levels.items():
        months[datetime.fromordinal(d).month].append(v)
        weeks[d - (d - last - 1) % 7].append(v)
    return BaseLoad(
        current=median(recent),
        year=median(levels.values()),
        kwh_year=fmean(median(v) for v in months.values()) * 8.76,
        hours=hours,
        nights=len(levels),
        trend=[(w, median(v)) for w, v in sorted(weeks.items())],
    )


@dataclass(slots=True)
class Usage:
    """What is known about one device."""

    hours: int
    average: float
    """Average watts, pauses included."""
    base_share: float
    """Watts that belong to the base load."""
    kwh_year: float
    months: int
    shape: Series
    """Expected watts for every hour of the year."""


def quality(hours: int, months: int) -> str:
    """How far a projection can be trusted."""
    if hours <= 0:
        return "none"
    if hours < 24:
        return "rough"
    if hours < 7 * 24:
        return "usable"
    return "very_good" if months >= 9 else "good"


def usage(series: Series, clock: Clock, kind: str) -> Usage | None:
    """Project the measured hours of a device to a whole year."""
    values = known(series)
    if not values:
        return None
    cleaned = series
    if kind != KIND_SOMETIMES and len(values) >= 7 * 24:
        clipped = iter(clip_outliers(values))
        cleaned = [NAN if math.isnan(v) else next(clipped) for v in series]
    # First average per hour of the day, so that a measurement of 30 hours does
    # not count the evening twice. Then per month, so that seasons count evenly.
    by_month: dict[int, list[list[float]]] = defaultdict(lambda: [[] for _ in range(24)])
    for value, hour, month in zip(cleaned, clock.hour, clock.month, strict=True):
        if not math.isnan(value):
            by_month[month][hour].append(value)
    month_profile: dict[int, list[float]] = {}
    for month, slots in by_month.items():
        means = [fmean(s) if s else NAN for s in slots]
        level = fmean(known(means))
        month_profile[month] = [level if math.isnan(v) else v for v in means]
    typical = [fmean(p[h] for p in month_profile.values()) for h in range(24)]
    shape = [
        value if not math.isnan(value) else month_profile.get(month, typical)[hour]
        for value, hour, month in zip(cleaned, clock.hour, clock.month, strict=True)
    ]
    recent = known(cleaned[-RECENT_DAYS * 24 :]) or known(cleaned)
    if kind == KIND_SOMETIMES:
        ordered = sorted(recent)
        share = ordered[len(ordered) // 4]
    else:
        slots24: list[list[float]] = [[] for _ in range(24)]
        for value, hour in zip(
            cleaned[-RECENT_DAYS * 24 :], clock.hour[-RECENT_DAYS * 24 :], strict=True
        ):
            if not math.isnan(value):
                slots24[hour].append(value)
        filled = [fmean(s) for s in slots24 if s]
        share = fmean(filled) if filled else fmean(recent)
    kwh = sum(shape) / 1000 * 8760 / len(shape)
    # Months only count when at least two days of them were measured.
    full = sum(1 for slots in by_month.values() if sum(map(len, slots)) >= 48)
    return Usage(
        hours=len(values),
        average=kwh / 8.76,
        base_share=max(0.0, share),
        kwh_year=kwh,
        months=full,
        shape=shape,
    )


def without_occasional(house: Series, occasional: Sequence[tuple[Series, float]]) -> Series:
    """Take devices that only run sometimes out of the house load, except their standby."""
    result = list(house)
    for series, standby in occasional:
        for i, value in enumerate(series):
            if not math.isnan(value) and value > standby:
                result[i] = not_negative(result[i] - (value - standby))
    return result


# --- solar and battery ----------------------------------------------------------------


def solar_estimate(clock: Clock, latitude: float, kwp: float) -> Series:
    """A plain solar year for hours without own measurements.

    Sun height for the latitude and typical clouds per season. Good enough to
    tell months with surplus from months without. Own values replace it.
    """
    lat = math.radians(latitude)
    # Typical share of a clear day, January to December, northern hemisphere.
    sky = [0.42, 0.50, 0.62, 0.70, 0.72, 0.75, 0.78, 0.76, 0.70, 0.55, 0.42, 0.36]
    raw: Series = []
    day_factor: dict[int, float] = {}
    for hour, month, day, yearday in zip(
        clock.hour, clock.month, clock.day, clock.yearday, strict=True
    ):
        tilt = math.radians(23.45) * math.sin(2 * math.pi * (284 + yearday) / 365)
        # The sun is highest around 12:30 on average over the year.
        angle = math.radians(15 * (hour + 0.5 - 12.5))
        height = math.sin(lat) * math.sin(tilt) + math.cos(lat) * math.cos(tilt) * math.cos(angle)
        season = month - 1 if latitude >= 0 else (month + 5) % 12
        if day not in day_factor:
            # Repeatable mix of dull and bright days (average 1).
            day_factor[day] = (0.35, 1.3, 0.8, 1.45, 0.6, 1.5, 1.0)[(day * 5) % 7]
        share = min(1.0, sky[season] * day_factor[day])
        raw.append(max(0.0, height) ** 1.15 * share)
    total = sum(raw)
    if total <= 0:
        return [0.0] * len(raw)
    per_kwp = min(1500.0, max(800.0, 1350 - 30 * (abs(latitude) - 37)))
    scale = kwp * per_kwp * 1000 * len(raw) / 8760 / total
    return [v * scale for v in raw]


@dataclass(slots=True)
class Battery:
    """A home battery, kilowatt hours."""

    capacity: float
    efficiency: float = 0.9
    """Share of the charged energy that comes out again."""


@dataclass(slots=True)
class Year:
    """Result of one simulated year."""

    cost: float
    cost_by_month: list[float]
    imported: list[float]


def simulate(
    load: Series,
    solar: Series | None,
    battery: Battery | None,
    price: float,
    feed_in: float,
    clock: Clock,
) -> Year:
    """Play a year hour by hour: solar first, then battery, then grid."""
    months = [0.0] * 12
    imported: list[float] = []
    capacity = battery.capacity if battery else 0.0
    one_way = math.sqrt(battery.efficiency) if battery else 1.0
    power = capacity / 2
    stored = 0.0
    for i, watts in enumerate(load):
        rest = ((solar[i] if solar else 0.0) - watts) / 1000
        bought = 0.0
        if rest >= 0:
            charge = min(rest, power, (capacity - stored) / one_way)
            stored += charge * one_way
            cost = -(rest - charge) * feed_in
        else:
            discharge = min(-rest, power, stored * one_way)
            stored -= discharge / one_way
            bought = -rest - discharge
            cost = bought * price
        months[clock.month[i] - 1] += cost
        imported.append(bought)
    return Year(cost=sum(months), cost_by_month=months, imported=imported)


@dataclass(slots=True)
class Saving:
    """What replacing a device brings."""

    kwh: float
    money: float
    money_without_solar: float
    value: float
    """Money per saved kilowatt hour."""
    years: float | None
    verdict: str


def verdict(saving: float, years: float | None) -> str:
    """Plain answer to "is it worth it?"."""
    if saving <= 0 or years is None:
        return "no_saving"
    if years <= 8:
        return "yes"
    return "borderline" if years <= 15 else "no"


@dataclass(slots=True)
class House:
    """Everything needed to value a saved kilowatt hour."""

    load: Series
    solar: Series | None
    battery: Battery | None
    price: float
    feed_in: float
    clock: Clock
    normal: Year = field(init=False)

    def __post_init__(self) -> None:
        """Play the year once as it is."""
        self.normal = self._play(self.load)

    def _play(self, load: Series) -> Year:
        return simulate(load, self.solar, self.battery, self.price, self.feed_in, self.clock)

    def money_for(self, less: Series) -> tuple[float, list[float]]:
        """Money saved per year, and per month, when the house uses ``less`` watts less."""
        changed = self._play([a - b for a, b in zip(self.load, less, strict=True)])
        months = [
            a - b for a, b in zip(self.normal.cost_by_month, changed.cost_by_month, strict=True)
        ]
        return sum(months), months

    def value_by_month(self) -> list[float]:
        """Value of a saved kilowatt hour per month for something that always runs."""
        watts = 50.0
        _, money = self.money_for([watts] * len(self.load))
        hours = [0] * 12
        for month in self.clock.month:
            hours[month - 1] += 1
        return [m / (h * watts / 1000) if h else NAN for m, h in zip(money, hours, strict=True)]

    def replace(self, old: Usage, new_kwh: float, cost: float) -> Saving:
        """Compare a device with its replacement."""
        share = 1 - new_kwh / old.kwh_year if old.kwh_year > 0 else 0.0
        kwh = old.kwh_year - new_kwh
        money, _ = self.money_for([v * share for v in old.shape])
        years = cost / money if money > 0.5 else None
        return Saving(
            kwh=kwh,
            money=money,
            money_without_solar=kwh * self.price,
            value=money / kwh if abs(kwh) > 0.1 else NAN,
            years=years,
            verdict=verdict(money if money > 0.5 else 0, years),
        )


def deviation(simulated: Series, measured: Series) -> float | None:
    """How far the simulation is from the grid meter, as a share (0.1 = 10 % too high)."""
    pairs = [(s, m) for s, m in zip(simulated, measured, strict=True) if not math.isnan(m)]
    if len(pairs) < MIN_CHECK_HOURS:
        return None
    real = sum(m for _, m in pairs)
    return sum(s for s, _ in pairs) / real - 1 if real > 20 else None
