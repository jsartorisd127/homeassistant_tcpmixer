"""Initial Yamaha DM3 RCP adapter; hardware validation is still required."""
from .protocol import MixerAdapter, MixerChannel
from .transport import AsyncTcpTransport

DB_MIN, DB_MAX = -138.0, 10.0


def db_to_yamaha(value: float | None) -> int:
    """Convert dB to Yamaha x100 integer; -32768 represents -infinity."""
    if value is None:
        return -32768
    if not DB_MIN <= value <= DB_MAX:
        raise ValueError(f"Fader value must be between {DB_MIN} and {DB_MAX} dB")
    return round(value * 100)


def yamaha_to_db(value: int) -> float | None:
    """Convert Yamaha fader integer to dB."""
    return None if value == -32768 else value / 100


def _last_int(response: str, parameter: str) -> int:
    """Extract a trailing integer from a simple RCP response."""
    try:
        return int(response.split()[-1])
    except (ValueError, IndexError) as err:
        raise RuntimeError(f"Unrecognized DM3 {parameter} response: {response!r}") from err


class YamahaDM3Adapter(MixerAdapter):
    """DM3 TCP RCP adapter. Paths/indexes are provisional pending device captures."""

    def __init__(self, transport: AsyncTcpTransport) -> None:
        self.transport = transport

    @staticmethod
    def fader_path(channel: MixerChannel) -> str:
        return {
            "input_mono": "MIXER:Current/InCh/Fader/Level",
            "input_stereo": "MIXER:Current/StInCh/Fader/Level",
            "output_stereo": "MIXER:Current/Master/Fader/Level",
            "output_mix": "MIXER:Current/Mix/Fader/Level",
            "output_matrix": "MIXER:Current/Matrix/Fader/Level",
        }[channel.kind]

    @staticmethod
    def index(channel: MixerChannel) -> tuple[int, int]:
        if channel.kind in ("input_stereo", "output_stereo"):
            return 0, 0
        return (channel.number or 1) - 1, 0

    @staticmethod
    def on_path(channel: MixerChannel) -> str:
        return YamahaDM3Adapter.fader_path(channel).rsplit("/", 1)[0] + "/On"

    async def _get(self, path: str, channel: MixerChannel) -> str:
        a, b = self.index(channel)
        return await self.transport.request(f"get {path} {a} {b}")

    async def _set(self, path: str, channel: MixerChannel, value: int) -> None:
        a, b = self.index(channel)
        response = await self.transport.request(f"set {path} {a} {b} {value}")
        if not response.startswith("OK"):
            raise RuntimeError(f"DM3 rejected command: {response}")

    async def async_read_channel(self, channel: MixerChannel) -> dict:
        fader_response = await self._get(self.fader_path(channel), channel)
        on_response = await self._get(self.on_path(channel), channel)
        return {
            "fader": yamaha_to_db(_last_int(fader_response, "fader")),
            "on": bool(_last_int(on_response, "On")),
        }

    async def async_set_mute(self, channel: MixerChannel, muted: bool) -> None:
        # Assumes On=1 means audible and On=0 means muted. Verify polarity on
        # the actual DM3-D before enabling these controls in daily use.
        await self._set(self.on_path(channel), channel, 0 if muted else 1)

    async def async_set_fader(self, channel: MixerChannel, db: float | None) -> None:
        await self._set(self.fader_path(channel), channel, db_to_yamaha(db))
