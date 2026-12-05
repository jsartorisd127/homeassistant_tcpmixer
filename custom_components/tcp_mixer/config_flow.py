"""Configuration and channel options flows."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import callback
from .const import DEFAULT_PORT, DOMAIN


class TcpMixerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure a TCP mixer."""
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            await self.async_set_unique_id(f"{user_input[CONF_HOST]}:{user_input[CONF_PORT]}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=f"TCP Mixer ({user_input[CONF_HOST]})", data=user_input
            )
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_HOST): str,
            vol.Optional(CONF_PORT, default=DEFAULT_PORT): vol.Coerce(int),
        }))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return TcpMixerOptionsFlow(config_entry)


class TcpMixerOptionsFlow(config_entries.OptionsFlow):
    """Select channel families and controls."""

    def __init__(self, config_entry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        current = self.config_entry.options
        if user_input is not None:
            for key, maximum in (("input_mono", 16), ("output_mix", 6), ("output_matrix", 2)):
                value = user_input[key]
                if value != "all" and any(int(x) < 1 or int(x) > maximum for x in value):
                    return self.async_abort(reason="invalid_selection")
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(step_id="init", data_schema=vol.Schema({
            vol.Required("input_mono", default=current.get("input_mono", "all")):
                vol.Any("all", [vol.In([str(i) for i in range(1, 17)])]),
            vol.Required("input_stereo", default=current.get("input_stereo", True)): bool,
            vol.Required("output_stereo", default=current.get("output_stereo", True)): bool,
            vol.Required("output_mix", default=current.get("output_mix", "all")):
                vol.Any("all", [vol.In([str(i) for i in range(1, 7)])]),
            vol.Required("output_matrix", default=current.get("output_matrix", "all")):
                vol.Any("all", [vol.In(["1", "2"])]),
            vol.Required("mute", default=current.get("mute", True)): bool,
            vol.Required("fader", default=current.get("fader", True)): bool,
            vol.Required("scan_interval", default=current.get("scan_interval", 10)):
                vol.All(vol.Coerce(int), vol.Range(min=3, max=300)),
        }))
