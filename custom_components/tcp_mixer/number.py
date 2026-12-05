"""Fader level number entities."""
from homeassistant.components.number import NumberEntity, NumberMode
from .entity import MixerEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    if entry.options.get("fader", True):
        async_add_entities([MixerFader(coordinator, ch) for ch in coordinator.channels])


class MixerFader(MixerEntity, NumberEntity):
    """Fader in dB; -infinity is represented by the channel mute control."""
    _attr_native_min_value = -138.0
    _attr_native_max_value = 10.0
    _attr_native_step = 0.1
    _attr_native_unit_of_measurement = "dB"
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator, channel):
        super().__init__(coordinator, channel, "fader")
        self._attr_name = f"{channel.name} Fader"

    @property
    def native_value(self):
        value = self.coordinator.data.get(self.channel.key, {}).get("fader")
        return value if isinstance(value, (int, float)) else None

    async def async_set_native_value(self, value):
        await self.coordinator.async_set_fader(self.channel, value)
