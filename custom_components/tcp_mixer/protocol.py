"""Protocol-neutral mixer contracts."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MixerChannel:
    """Logical channel independent of physical transport."""
    key: str
    name: str
    kind: str
    number: int | None = None


class MixerAdapter(ABC):
    """Operations required by Home Assistant platforms."""

    @abstractmethod
    async def async_read_channel(self, channel: MixerChannel) -> dict:
        """Read channel state."""

    @abstractmethod
    async def async_set_mute(self, channel: MixerChannel, muted: bool) -> None:
        """Set channel mute."""

    @abstractmethod
    async def async_set_fader(self, channel: MixerChannel, db: float | None) -> None:
        """Set fader level in dB; None is negative infinity."""
