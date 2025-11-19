"""Constants for the Napco iBridge integration."""

DOMAIN = "napco_ibridge"

# Configuration keys
CONF_PANEL_ADDRESS = "panel_address"
CONF_STATUS_INTERVAL = "status_interval"
CONF_AUTO_RECONNECT = "auto_reconnect"
CONF_MAX_RECONNECT_ATTEMPTS = "max_reconnect_attempts"
CONF_RECONNECT_INTERVAL = "reconnect_interval"
CONF_MAX_RECONNECT_INTERVAL = "max_reconnect_interval"
CONF_CONNECTION_TIMEOUT = "connection_timeout"

# Default values
DEFAULT_STATUS_INTERVAL = 1.0
DEFAULT_AUTO_RECONNECT = True
DEFAULT_MAX_RECONNECT_ATTEMPTS = 0  # Unlimited
DEFAULT_RECONNECT_INTERVAL = 1.0
DEFAULT_MAX_RECONNECT_INTERVAL = 60.0
DEFAULT_CONNECTION_TIMEOUT = 30.0

# Alarm states mapping
NAPCO_TO_HA_STATE = {
    "DISARMED": "disarmed",
    "AWAY": "armed_away", 
    "STAY": "armed_home",
    "NIGHT": "armed_night",
    "ARMING_AWAY": "arming",
    "ARMING_STAY": "arming", 
    "ARMING_NIGHT": "arming",
    "NOT_READY": "disarmed"
}

# Service names
SERVICE_SEND_BUTTONS = "send_buttons"