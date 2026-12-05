"""Persistent serialized newline-delimited TCP transport."""
import asyncio
import logging

_LOGGER = logging.getLogger(__name__)


class TcpTransportError(Exception):
    """TCP transport failure."""


class AsyncTcpTransport:
    """Own one persistent TCP connection and serialize request/response pairs."""

    def __init__(self, host: str, port: int, timeout: float = 3.0) -> None:
        self.host, self.port, self.timeout = host, port, timeout
        self._reader = None
        self._writer = None
        self._lock = asyncio.Lock()

    @property
    def connected(self) -> bool:
        return self._writer is not None and not self._writer.is_closing()

    async def connect(self) -> None:
        if self.connected:
            return
        try:
            self._reader, self._writer = await asyncio.wait_for(
                asyncio.open_connection(self.host, self.port), self.timeout
            )
        except (OSError, asyncio.TimeoutError) as err:
            raise TcpTransportError(f"Unable to connect to {self.host}:{self.port}") from err
        _LOGGER.debug("Connected to mixer at %s:%s", self.host, self.port)

    async def request(self, command: str) -> str:
        if "\n" in command or "\r" in command:
            raise ValueError("Commands must be a single line")
        async with self._lock:
            await self.connect()
            try:
                self._writer.write(command.encode("ascii") + b"\n")
                await asyncio.wait_for(self._writer.drain(), self.timeout)
                response = await asyncio.wait_for(self._reader.readline(), self.timeout)
                if not response:
                    raise TcpTransportError("Mixer closed the connection")
                return response.decode("ascii", errors="replace").rstrip("\r\n")
            except (OSError, asyncio.TimeoutError) as err:
                await self.close()
                raise TcpTransportError("TCP request failed") from err

    async def close(self) -> None:
        writer, self._writer = self._writer, None
        self._reader = None
        if writer:
            writer.close()
            try:
                await writer.wait_closed()
            except OSError:
                pass
