"""Home Assistant TCP Mixer integration."""
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import PLATFORMS
from .coordinator import MixerCoordinator
from .dm3 import YamahaDM3Adapter
from .transport import AsyncTcpTransport


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    transport = AsyncTcpTransport(entry.data["host"], entry.data["port"])
    coordinator = MixerCoordinator(hass, entry, YamahaDM3Adapter(transport))
    await coordinator.async_setup()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        await entry.runtime_data.async_shutdown()
    return ok
