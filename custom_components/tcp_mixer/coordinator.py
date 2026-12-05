"""Shared selected-channel state coordinator."""
from datetime import timedelta
import logging

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .dm3 import YamahaDM3Adapter
from .protocol import MixerChannel

_LOGGER = logging.getLogger(__name__)


def configured_channels(options: dict) -> list[MixerChannel]:
    """Build the full supported inventory, filtered by options."""
    def nums(value, maximum):
        return list(range(1, maximum + 1)) if value == "all" else [int(x) for x in (value or [])]
    result = [MixerChannel(f"input_mono_{n}", f"Input {n}", "input_mono", n)
              for n in nums(options.get("input_mono", "all"), 16)]
    if options.get("input_stereo", True):
        result.append(MixerChannel("input_stereo", "Stereo Input", "input_stereo"))
    if options.get("output_stereo", True):
        result.append(MixerChannel("output_stereo", "Stereo Output", "output_stereo"))
    result += [MixerChannel(f"output_mix_{n}", f"Mix {n}", "output_mix", n)
               for n in nums(options.get("output_mix", "all"), 6)]
    result += [MixerChannel(f"output_matrix_{n}", f"Matrix {n}", "output_matrix", n)
               for n in nums(options.get("output_matrix", "all"), 2)]
    return result


class MixerCoordinator(DataUpdateCoordinator):
    """One coordinator and adapter per configured mixer."""

    def __init__(self, hass, entry, adapter: YamahaDM3Adapter):
        self.entry, self.adapter = entry, adapter
        self.channels = configured_channels(dict(entry.options))
        interval = int(entry.options.get("scan_interval", 10))
        super().__init__(hass, _LOGGER, name="TCP Mixer",
                         update_interval=timedelta(seconds=max(3, interval)))

    async def async_setup(self):
        await self.async_config_entry_first_refresh()

    async def _async_update_data(self):
        try:
            return {c.key: await self.adapter.async_read_channel(c) for c in self.channels}
        except Exception as err:
            raise UpdateFailed(f"Unable to read mixer state: {err}") from err

    async def async_shutdown(self):
        await self.adapter.transport.close()

    async def async_set_mute(self, channel, muted):
        await self.adapter.async_set_mute(channel, muted)
        await self.async_request_refresh()

    async def async_set_fader(self, channel, db):
        await self.adapter.async_set_fader(channel, db)
        await self.async_request_refresh()
