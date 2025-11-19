"""Data update coordinator for Napco iBridge."""

import asyncio
import logging
from datetime import timedelta
from typing import Any, Dict, Optional

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from napco_ibridge import IBridgeClient, ConnectionState

from .const import DOMAIN, DEFAULT_STATUS_INTERVAL

_LOGGER = logging.getLogger(__name__)


class NapcoDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching data from the Napco panel."""

    def __init__(self, hass: HomeAssistant, host: str):
        """Initialize."""
        self.host = host
        self.client: Optional[IBridgeClient] = None
        self._status_data: Dict[str, Any] = {}
        self._connection_state = ConnectionState.DISCONNECTED
        self._available = False

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_STATUS_INTERVAL),
        )

    async def async_setup(self):
        """Set up the coordinator."""
        self.client = IBridgeClient(
            self.host,
            auto_reconnect=True,
            max_reconnect_attempts=0,  # Unlimited retries
            reconnect_interval=1.0,
            max_reconnect_interval=60.0
        )
        success = await self.client.connect(
            on_update=self._handle_status_update,
            on_connection_state=self._handle_connection_state
        )
        if not success:
            raise UpdateFailed(f"Failed to connect to panel at {self.host}")

        _LOGGER.info(f"Connected to Napco panel at {self.host}")

    async def async_shutdown(self):
        """Shutdown the coordinator."""
        if self.client:
            await self.client.disconnect()

    async def _handle_status_update(self, status_data: Dict[str, Any]):
        """Handle status updates from the panel."""
        self._status_data = status_data
        self.async_set_updated_data(status_data)

    async def _handle_connection_state(self, new_state, old_state):
        """Handle connection state changes."""
        # Convert ConnectionState enum to string for HA compatibility
        state_name = new_state.name if hasattr(new_state, 'name') else str(new_state)
        self._connection_state = state_name
        
        # Update availability based on connection state
        was_available = self._available
        self._available = state_name == "CONNECTED"
        
        if was_available != self._available:
            # Notify entities of availability change
            self.async_update_listeners()
            
        _LOGGER.info(f"Panel connection state changed: {old_state} -> {new_state}")
        
        if state_name == "FAILED":
            _LOGGER.warning("Panel connection failed - auto-reconnection should handle this")
        elif state_name == "RECONNECTING":
            _LOGGER.info("Attempting to reconnect to panel...")
        elif state_name == "CONNECTED":
            _LOGGER.info("Panel connection restored")

    async def _async_update_data(self):
        """Fetch data from the panel."""
        # The actual updates come through the callback, so we return the cached data
        return self._status_data

    async def send_buttons(self, button_codes: list):
        """Send button presses to the panel."""
        if not self.client:
            raise UpdateFailed("Not connected to panel")

        if not self._available:
            raise UpdateFailed("Panel not available - check connection")

        success = await self.client.send_buttons(button_codes)
        if not success:
            raise UpdateFailed("Failed to send buttons to panel")

        _LOGGER.debug(f"Sent buttons: {button_codes}")

    @property
    def arm_status(self) -> str:
        """Get current arm status."""
        return self._status_data.get('arm_status', 'NOT_READY')

    @property
    def panel_data(self) -> Dict[str, Any]:
        """Get raw panel data."""
        return self._status_data.get('raw_data', {})

    @property
    def text_line1(self) -> str:
        """Get display line 1."""
        return self.panel_data.get('text_line1', '')

    @property
    def text_line2(self) -> str:
        """Get display line 2."""
        return self.panel_data.get('text_line2', '')

    @property
    def is_connected(self) -> bool:
        """Check if connected to panel."""
        return self._available

    @property
    def connection_state(self) -> str:
        """Get current connection state."""
        return self._connection_state

    @property
    def available(self) -> bool:
        """Check if panel is available."""
        return self._available