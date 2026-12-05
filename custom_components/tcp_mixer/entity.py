"""Base mixer entity."""
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN


class MixerEntity(CoordinatorEntity):
    """Entity associated with one logical mixer channel."""
    _attr_has_entity_name = True

    def __init__(self, coordinator, channel, suffix):
        super().__init__(coordinator)
        self.channel = channel
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{channel.key}_{suffix}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry.entry_id)},
            name="TCP Mixer", manufacturer="Yamaha", model="DM3 / DM3-D"
        )
