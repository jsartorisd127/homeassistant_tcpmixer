"""Channel mute switches."""
from homeassistant.components.switch import SwitchEntity
from .entity import MixerEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    if entry.options.get("mute", True):
        async_add_entities([MixerMuteSwitch(coordinator, ch) for ch in coordinator.channels])


class MixerMuteSwitch(MixerEntity, SwitchEntity):
    """Mute/on control. Confirm On polarity on the target firmware first."""

    def __init__(self, coordinator, channel):
        super().__init__(coordinator, channel, "mute")
        self._attr_name = f"{channel.name} Mute"

    @property
    def is_on(self):
        state = self.coordinator.data.get(self.channel.key, {})
        value = state.get("on")
        return None if value is None else not value

    async def async_turn_on(self, **kwargs):
        await self.coordinator.async_set_mute(self.channel, True)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.async_set_mute(self.channel, False)
