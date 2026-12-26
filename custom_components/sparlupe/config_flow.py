"""Setup assistant for Sparlupe."""

from __future__ import annotations

from typing import Any, Literal

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector
import voluptuous as vol

from .const import CONF_FEED_IN, CONF_IMPORT, CONF_PRICE, CONF_PV_KWP, DOMAIN, NAME
from .sources import EnergySources, async_energy_sources


def _number(unit: str, step: float | Literal["any"], minimum: float = 0) -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=minimum,
            max=1000,
            step=step,
            unit_of_measurement=unit,
            mode=selector.NumberSelectorMode.BOX,
        )
    )


def _schema(currency: str, sources: EnergySources, values: dict[str, Any]) -> dict[Any, Any]:
    price = values.get(CONF_PRICE, sources.price)
    fields: dict[Any, Any] = {
        vol.Required(CONF_PRICE, default=round(price, 4) if price else vol.UNDEFINED): _number(
            f"{currency}/kWh", "any", 0.0001
        ),
    }
    if sources.solar:
        fields[
            vol.Required(CONF_FEED_IN, default=values.get(CONF_FEED_IN, sources.feed_in or 0))
        ] = _number(f"{currency}/kWh", "any")
        fields[vol.Optional(CONF_PV_KWP, default=values.get(CONF_PV_KWP) or vol.UNDEFINED)] = (
            _number("kWp", 0.01)
        )
    return fields


class SparlupeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ask only for what the Energy dashboard does not know."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for the prices."""
        if user_input is not None:
            return self.async_create_entry(title=NAME, data=user_input)
        sources = await async_energy_sources(self.hass)
        if not sources.usable:
            return self.async_abort(reason="no_energy_dashboard")
        fields = _schema(self.hass.config.currency, sources, {})
        if sources.devices:
            fields[vol.Required(CONF_IMPORT, default=True)] = selector.BooleanSelector()
        return self.async_show_form(step_id="user", data_schema=vol.Schema(fields))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> SparlupeOptionsFlow:
        """Return the options flow."""
        return SparlupeOptionsFlow()


class SparlupeOptionsFlow(OptionsFlow):
    """Change the prices later."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show the same form as during setup."""
        if user_input is not None:
            return self.async_create_entry(data={CONF_PV_KWP: None, **user_input})
        sources = await async_energy_sources(self.hass)
        values = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(_schema(self.hass.config.currency, sources, values)),
        )
