"""Find out what the Energy dashboard already knows about the house."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from homeassistant.components.energy.data import async_get_manager
from homeassistant.core import HomeAssistant


@dataclass(slots=True)
class EnergySources:
    """Statistics of the house, taken from the Energy dashboard."""

    grid_in: list[str] = field(default_factory=list)
    grid_out: list[str] = field(default_factory=list)
    solar: list[str] = field(default_factory=list)
    battery_in: list[str] = field(default_factory=list)
    battery_out: list[str] = field(default_factory=list)
    battery_kwh: float = 0.0
    home_power: str | None = None
    home_energy: str | None = None
    price: float | None = None
    feed_in: float | None = None
    devices: list[dict[str, Any]] = field(default_factory=list)

    @property
    def usable(self) -> bool:
        """Whether the consumption of the house can be worked out."""
        return bool(self.grid_in or self.home_power or self.home_energy)

    @property
    def energy_ids(self) -> set[str]:
        """Every statistic that counts energy."""
        ids = {*self.grid_in, *self.grid_out, *self.solar, *self.battery_in, *self.battery_out}
        if self.home_energy:
            ids.add(self.home_energy)
        return ids


def _price(hass: HomeAssistant, number: Any, entity_id: Any) -> float | None:
    if isinstance(number, (int, float)):
        return float(number)
    if entity_id and (state := hass.states.get(entity_id)):
        try:
            return float(state.state)
        except ValueError:
            return None
    return None


async def async_energy_sources(hass: HomeAssistant) -> EnergySources:
    """Read the settings of the Energy dashboard."""
    prefs: dict[str, Any] = dict((await async_get_manager(hass)).data or {})
    result = EnergySources(devices=list(prefs.get("device_consumption") or []))
    for source in prefs.get("energy_sources") or []:
        start, end = source.get("stat_energy_from"), source.get("stat_energy_to")
        match source.get("type"):
            case "grid":
                if start:
                    result.grid_in.append(start)
                if end:
                    result.grid_out.append(end)
                if result.price is None:
                    result.price = _price(
                        hass, source.get("number_energy_price"), source.get("entity_energy_price")
                    )
                if result.feed_in is None:
                    result.feed_in = _price(
                        hass,
                        source.get("number_energy_price_export"),
                        source.get("entity_energy_price_export"),
                    )
            case "solar":
                if start:
                    result.solar.append(start)
            case "battery":
                if start:
                    result.battery_out.append(start)
                if end:
                    result.battery_in.append(end)
                result.battery_kwh += float(source.get("capacity") or 0)
            case "home":
                result.home_power = source.get("stat_rate")
                result.home_energy = end or start
    return result
