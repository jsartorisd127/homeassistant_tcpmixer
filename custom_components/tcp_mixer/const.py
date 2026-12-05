"""Integration constants."""
from datetime import timedelta
DOMAIN = "tcp_mixer"
PLATFORMS = ["switch", "number"]
DEFAULT_PORT = 49280
DEFAULT_SCAN_INTERVAL = timedelta(seconds=10)
