"""Alarm control panel for Napco iBridge."""

import logging
from typing import Any, Dict, Optional

from homeassistant.components.alarm_control_panel import (
    AlarmControlPanelEntity,
    AlarmControlPanelEntityFeature,
    CodeFormat,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    STATE_ALARM_ARMED_AWAY,
    STATE_ALARM_ARMED_HOME,
    STATE_ALARM_ARMED_NIGHT,
    STATE_ALARM_ARMING,
    STATE_ALARM_DISARMED,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback, async_get_current_platform
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from napco_ibridge import BUTTONS

from .const import DOMAIN, NAPCO_TO_HA_STATE, SERVICE_SEND_BUTTONS
from .coordinator import NapcoDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

# Button mappings for common alarm functions
BUTTON_MAPPINGS = {
    "disarm": [],  # User will need to enter code
    "arm_away": [BUTTONS.BUTTON_INSTANT_AWAY],
    "arm_home": [BUTTONS.BUTTON_INTERIOR_STAY],
    "arm_night": [BUTTONS.BUTTON_INTERIOR_STAY_LONG],
}


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up alarm control panel from config entry."""
    coordinator = hass.data[DOMAIN][config_entry.entry_id]
    
    async_add_entities([NapcoAlarmPanel(coordinator)])
    
    # Register services
    platform = async_get_current_platform()
    
    platform.async_register_entity_service(
        SERVICE_SEND_BUTTONS,
        {
            "buttons": {"type": "list", "required": True}
        },
        "async_send_buttons",
    )


class NapcoAlarmPanel(CoordinatorEntity, AlarmControlPanelEntity):
    """Representation of a Napco alarm panel."""

    def __init__(self, coordinator: NapcoDataUpdateCoordinator):
        """Initialize the alarm panel."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.host}_alarm_panel"
        self._attr_name = f"Napco Panel {coordinator.host}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, coordinator.host)},
            "name": f"Napco Panel {coordinator.host}",
            "manufacturer": "Napco",
            "model": "iBridge Compatible Panel",
        }

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        return self.coordinator.available

    @property
    def supported_features(self) -> AlarmControlPanelEntityFeature:
        """Return the list of supported features."""
        return (
            AlarmControlPanelEntityFeature.ARM_HOME
            | AlarmControlPanelEntityFeature.ARM_AWAY
            | AlarmControlPanelEntityFeature.ARM_NIGHT
        )

    @property
    def code_format(self) -> CodeFormat:
        """Return the code format."""
        return CodeFormat.NUMBER

    @property
    def state(self) -> str:
        """Return the state of the alarm panel."""
        napco_state = self.coordinator.arm_status
        return NAPCO_TO_HA_STATE.get(napco_state, STATE_ALARM_DISARMED)

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Return extra state attributes."""
        return {
            "text_line1": self.coordinator.text_line1,
            "text_line2": self.coordinator.text_line2,
            "raw_status": self.coordinator.arm_status,
            "panel_data": self.coordinator.panel_data,
            "connection_state": self.coordinator.connection_state,
            "panel_available": self.coordinator.available,
        }

    async def async_alarm_disarm(self, code: Optional[str] = None) -> None:
        """Send disarm command to alarm."""
        if not code:
            _LOGGER.error("Code is required for disarm")
            return
            
        # Convert code to button presses
        button_sequence = []
        for digit in code:
            if digit.isdigit():
                button_value = int(digit)
                if button_value == 0:
                    button_sequence.append(BUTTONS.BUTTON_0)
                else:
                    button_sequence.append(getattr(BUTTONS, f"BUTTON_{button_value}"))

        # Add enter/off button
        button_sequence.append(BUTTONS.BUTTON_ON_OFF_ENTER)

        await self.coordinator.send_buttons(button_sequence)

    async def async_alarm_arm_away(self, code: Optional[str] = None) -> None:
        """Send arm away command to alarm."""
        if code:
            await self._send_code_then_buttons(code, BUTTON_MAPPINGS["arm_away"])
        else:
            await self.coordinator.send_buttons(BUTTON_MAPPINGS["arm_away"])

    async def async_alarm_arm_home(self, code: Optional[str] = None) -> None:
        """Send arm home command to alarm."""
        if code:
            await self._send_code_then_buttons(code, BUTTON_MAPPINGS["arm_home"])
        else:
            await self.coordinator.send_buttons(BUTTON_MAPPINGS["arm_home"])

    async def async_alarm_arm_night(self, code: Optional[str] = None) -> None:
        """Send arm night command to alarm."""
        if code:
            await self._send_code_then_buttons(code, BUTTON_MAPPINGS["arm_night"])
        else:
            await self.coordinator.send_buttons(BUTTON_MAPPINGS["arm_night"])

    async def _send_code_then_buttons(self, code: str, buttons: list) -> None:
        """Send code followed by button sequence."""
        # Convert code to button presses
        button_sequence = []
        for digit in code:
            if digit.isdigit():
                button_value = int(digit)
                if button_value == 0:
                    button_sequence.append(BUTTONS.BUTTON_0)
                else:
                    button_sequence.append(getattr(BUTTONS, f"BUTTON_{button_value}"))

        # Add the command buttons
        button_sequence.extend(buttons)

        await self.coordinator.send_buttons(button_sequence)

    async def async_send_buttons(self, buttons: list) -> None:
        """Send custom button sequence to panel."""
        await self.coordinator.send_buttons(buttons)