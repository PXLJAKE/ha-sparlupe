"""Tests for the calculations, with houses whose true values are known."""

from __future__ import annotations

import math
import random
from zoneinfo import ZoneInfo

import pytest

from custom_components.sparlupe.calc import (
    NAN,
    Battery,
    Clock,
    House,
    base_load,
    deviation,
    quality,
    solar_estimate,
    usage,
    without_occasional,
)

TZ = ZoneInfo("Europe/Berlin")
FIRST = 1767222000 // 3600  # 2026-01-01 00:00 in Berlin
HOURS = 8760
CLOCK = Clock.build(FIRST, HOURS, TZ)


def family(always: float) -> list[float]:
    """A house with a known always-on load and people who use things by day."""
    rng = random.Random(3)
    return [
        always + (rng.gammavariate(1.2, 500) if 6 <= h < 23 else rng.gammavariate(0.3, 50))
        for h in CLOCK.hour
    ]


def test_base_load_finds_the_always_on_part() -> None:
    result = base_load(family(650), CLOCK)
    assert result is not None
    assert result.current == pytest.approx(650, rel=0.04)
    assert result.year == pytest.approx(650, rel=0.04)
    assert set(result.hours) <= {23, 0, 1, 2, 3, 4, 5}
    assert result.nights >= 360
    assert 50 <= len(result.trend) <= 54


def test_base_load_drops_after_a_replacement() -> None:
    house = family(650)
    for i in range(HOURS - 14 * 24, HOURS):
        house[i] -= 50
    result = base_load(house, CLOCK)
    assert result is not None
    assert result.current == pytest.approx(600, rel=0.04)
    assert result.year == pytest.approx(650, rel=0.04)


def test_base_load_works_for_night_shifts() -> None:
    house = [300 + (900 if h >= 20 or h < 8 else 0) for h in CLOCK.hour]
    result = base_load(house, CLOCK)
    assert result is not None
    assert result.current == pytest.approx(300)


def test_base_load_without_data() -> None:
    assert base_load([NAN] * HOURS, CLOCK) is None


def test_missing_hours_are_not_zero_watts() -> None:
    house = family(650)
    for i in range(0, HOURS, 3):
        house[i] = NAN
    result = base_load(house, CLOCK)
    assert result is None or result.current == pytest.approx(650, rel=0.06)


def test_occasional_device_keeps_its_standby_in_the_base_load() -> None:
    device = [1000.0 if h == 3 else 5.0 for h in CLOCK.hour]
    house = [400 + d for d in device]
    result = base_load(without_occasional(house, [(device, 5.0)]), CLOCK)
    assert result is not None
    assert result.current == pytest.approx(405)


def test_usage_counts_pauses_of_a_fridge() -> None:
    series = [NAN] * HOURS
    for i in range(48):
        series[HOURS - 48 + i] = 90.0 if i % 3 else 8.0
    result = usage(series, CLOCK, "cooling")
    assert result is not None
    average = (90 * 2 + 8) / 3
    assert result.base_share == pytest.approx(average, rel=0.01)
    assert result.kwh_year == pytest.approx(average * 8.76, rel=0.01)
    assert quality(result.hours, result.months) == "usable"


def test_usage_ignores_a_doubled_time_of_day() -> None:
    """30 measured hours must not count six hours of the day twice."""
    series = [NAN] * HOURS
    for i in range(HOURS - 30, HOURS):
        series[i] = 240.0 if CLOCK.hour[i] == CLOCK.hour[-1] else 0.0
    result = usage(series, CLOCK, "always")
    assert result is not None
    assert result.kwh_year == pytest.approx(10 * 8.76, rel=0.01)


def test_usage_of_an_occasional_device() -> None:
    series = [2000.0 if h == 10 else 1.0 for h in CLOCK.hour]
    result = usage(series, CLOCK, "sometimes")
    assert result is not None
    assert result.base_share == pytest.approx(1)
    assert result.kwh_year == pytest.approx((2000 + 23) * 365 / 1000, rel=0.01)
    assert quality(result.hours, result.months) == "very_good"
    assert usage([NAN] * HOURS, CLOCK, "always") is None


@pytest.mark.parametrize(
    ("hours", "months", "expected"),
    [(0, 0, "none"), (8, 1, "rough"), (30, 1, "usable"), (200, 1, "good"), (7000, 10, "very_good")],
)
def test_quality(hours: int, months: int, expected: str) -> None:
    assert quality(hours, months) == expected


def house_with(kwp: float, battery: float, load: float = 1400) -> House:
    solar = solar_estimate(CLOCK, 48.6, kwp) if kwp else None
    return House(
        load=[load] * HOURS,
        solar=solar,
        battery=Battery(battery) if battery else None,
        price=0.34,
        feed_in=0.07,
        clock=CLOCK,
    )


def test_without_solar_every_kwh_costs_the_full_price() -> None:
    house = house_with(0, 0)
    assert house.value_by_month() == pytest.approx([0.34] * 12)


def test_with_solar_and_battery_summer_is_worth_the_feed_in_rate() -> None:
    values = house_with(17, 28).value_by_month()
    assert values[0] == pytest.approx(0.34, abs=0.02)
    assert values[11] == pytest.approx(0.34, abs=0.02)
    assert values[5] == pytest.approx(0.07, abs=0.02)


def test_saving_is_never_worth_more_than_battery_losses_allow() -> None:
    for kwp, battery in ((5, 0), (8, 10), (17, 28)):
        for value in house_with(kwp, battery).value_by_month():
            assert 0.06 <= value <= 0.34 / 0.9 + 0.01


def test_energy_is_conserved() -> None:
    house = house_with(8, 0)
    assert house.solar is not None
    used = sum(house.load) / 1000
    sun = sum(house.solar) / 1000
    bought = sum(house.normal.imported)
    sold = (bought * 0.34 - house.normal.cost) / 0.07
    assert bought + sun == pytest.approx(used + sold)


def test_replacement() -> None:
    house = house_with(0, 0)
    old = usage([50.0] * HOURS, CLOCK, "cooling")
    assert old is not None
    good = house.replace(old, 100, 269)
    assert good.kwh == pytest.approx(338)
    assert good.money == pytest.approx(338 * 0.34)
    assert good.years == pytest.approx(269 / (338 * 0.34))
    assert good.verdict == "yes"
    assert house.replace(old, 100, 1200).verdict == "borderline"
    assert house.replace(old, 400, 900).verdict == "no"
    worse = house.replace(old, 500, 100)
    assert worse.years is None
    assert worse.verdict == "no_saving"


def test_replacement_with_solar_is_worth_less() -> None:
    old = usage([50.0] * HOURS, CLOCK, "cooling")
    assert old is not None
    result = house_with(17, 28).replace(old, 100, 269)
    assert result.money < result.money_without_solar
    assert result.value > 0.07


def test_solar_estimate_year() -> None:
    north = solar_estimate(CLOCK, 48.6, 10)
    assert sum(north) / 1000 == pytest.approx(10 * 1002, rel=0.01)
    june = sum(v for v, m in zip(north, CLOCK.month, strict=True) if m == 6)
    december = sum(v for v, m in zip(north, CLOCK.month, strict=True) if m == 12)
    assert june > 5 * december
    south = solar_estimate(CLOCK, -35, 10)
    june = sum(v for v, m in zip(south, CLOCK.month, strict=True) if m == 6)
    december = sum(v for v, m in zip(south, CLOCK.month, strict=True) if m == 12)
    assert december > june


def test_deviation() -> None:
    assert deviation([1.1] * 500, [1.0] * 500) == pytest.approx(0.1)
    assert deviation([1.0] * 500, [NAN] * 400 + [1.0] * 100) is None
    assert not math.isnan(sum(CLOCK.hour))
