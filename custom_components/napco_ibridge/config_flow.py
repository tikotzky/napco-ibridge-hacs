"""Config flow for Napco iBridge integration."""

import logging
from typing import Any, Dict, Optional
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
import homeassistant.helpers.config_validation as cv

# Import the discovery function (you'll need to add the napco_ibridge_py to PYTHONPATH or install it)
# For now we'll use a placeholder
# from napco_ibridge_py import discover_panel

from .const import (
    DOMAIN, CONF_STATUS_INTERVAL, DEFAULT_STATUS_INTERVAL,
    CONF_AUTO_RECONNECT, DEFAULT_AUTO_RECONNECT,
    CONF_MAX_RECONNECT_ATTEMPTS, DEFAULT_MAX_RECONNECT_ATTEMPTS,
    CONF_RECONNECT_INTERVAL, DEFAULT_RECONNECT_INTERVAL,
    CONF_MAX_RECONNECT_INTERVAL, DEFAULT_MAX_RECONNECT_INTERVAL,
    CONF_CONNECTION_TIMEOUT, DEFAULT_CONNECTION_TIMEOUT
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema({
    vol.Required(CONF_HOST): cv.string,
    vol.Optional(CONF_STATUS_INTERVAL, default=DEFAULT_STATUS_INTERVAL): vol.Coerce(float),
})

STEP_ADVANCED_DATA_SCHEMA = vol.Schema({
    vol.Optional(CONF_AUTO_RECONNECT, default=DEFAULT_AUTO_RECONNECT): cv.boolean,
    vol.Optional(CONF_MAX_RECONNECT_ATTEMPTS, default=DEFAULT_MAX_RECONNECT_ATTEMPTS): vol.Coerce(int),
    vol.Optional(CONF_RECONNECT_INTERVAL, default=DEFAULT_RECONNECT_INTERVAL): vol.Coerce(float),
    vol.Optional(CONF_MAX_RECONNECT_INTERVAL, default=DEFAULT_MAX_RECONNECT_INTERVAL): vol.Coerce(float),
    vol.Optional(CONF_CONNECTION_TIMEOUT, default=DEFAULT_CONNECTION_TIMEOUT): vol.Coerce(float),
})


class NapcoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Napco iBridge."""

    VERSION = 1

    async def async_step_user(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            # Store user input for next step
            self._user_input = user_input
            return await self.async_step_advanced()

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )

    async def async_step_advanced(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Handle advanced configuration step."""
        errors = {}

        if user_input is not None:
            # Combine basic and advanced config
            config_data = {**self._user_input, **user_input}
            host = config_data[CONF_HOST]
            
            # Validate connection
            try:
                # TODO: Add connection validation here
                # from napco_ibridge_py import IBridgeClient
                # client = IBridgeClient(host, auto_reconnect=config_data[CONF_AUTO_RECONNECT])
                # success = await client.connect()
                # await client.disconnect()
                # if not success:
                #     errors["base"] = "cannot_connect"
                pass
            except Exception:
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"

            if not errors:
                await self.async_set_unique_id(host)
                self._abort_if_unique_id_configured()
                
                return self.async_create_entry(
                    title=f"Napco Panel ({host})",
                    data=config_data,
                )

        return self.async_show_form(
            step_id="advanced",
            data_schema=STEP_ADVANCED_DATA_SCHEMA,
            errors=errors,
            description_placeholders={"host": self._user_input[CONF_HOST]},
        )

    async def async_step_discovery(self, discovery_info: Dict[str, Any]) -> FlowResult:
        """Handle discovery of a Napco panel."""
        host = discovery_info[CONF_HOST]
        
        await self.async_set_unique_id(host)
        self._abort_if_unique_id_configured()
        
        self.context["title_placeholders"] = {"host": host}
        
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Confirm discovery."""
        if user_input is not None:
            return self.async_create_entry(
                title=f"Napco Panel ({self.unique_id})",
                data={CONF_HOST: self.unique_id},
            )

        return self.async_show_form(step_id="confirm")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get options flow."""
        return NapcoOptionsFlowHandler(config_entry)


class NapcoOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options."""

    def __init__(self, config_entry):
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Optional(
                    CONF_STATUS_INTERVAL,
                    default=self.config_entry.options.get(
                        CONF_STATUS_INTERVAL, 
                        self.config_entry.data.get(CONF_STATUS_INTERVAL, DEFAULT_STATUS_INTERVAL)
                    ),
                ): vol.Coerce(float),
                vol.Optional(
                    CONF_AUTO_RECONNECT,
                    default=self.config_entry.options.get(
                        CONF_AUTO_RECONNECT,
                        self.config_entry.data.get(CONF_AUTO_RECONNECT, DEFAULT_AUTO_RECONNECT)
                    ),
                ): cv.boolean,
                vol.Optional(
                    CONF_MAX_RECONNECT_ATTEMPTS,
                    default=self.config_entry.options.get(
                        CONF_MAX_RECONNECT_ATTEMPTS,
                        self.config_entry.data.get(CONF_MAX_RECONNECT_ATTEMPTS, DEFAULT_MAX_RECONNECT_ATTEMPTS)
                    ),
                ): vol.Coerce(int),
                vol.Optional(
                    CONF_RECONNECT_INTERVAL,
                    default=self.config_entry.options.get(
                        CONF_RECONNECT_INTERVAL,
                        self.config_entry.data.get(CONF_RECONNECT_INTERVAL, DEFAULT_RECONNECT_INTERVAL)
                    ),
                ): vol.Coerce(float),
                vol.Optional(
                    CONF_MAX_RECONNECT_INTERVAL,
                    default=self.config_entry.options.get(
                        CONF_MAX_RECONNECT_INTERVAL,
                        self.config_entry.data.get(CONF_MAX_RECONNECT_INTERVAL, DEFAULT_MAX_RECONNECT_INTERVAL)
                    ),
                ): vol.Coerce(float),
                vol.Optional(
                    CONF_CONNECTION_TIMEOUT,
                    default=self.config_entry.options.get(
                        CONF_CONNECTION_TIMEOUT,
                        self.config_entry.data.get(CONF_CONNECTION_TIMEOUT, DEFAULT_CONNECTION_TIMEOUT)
                    ),
                ): vol.Coerce(float),
            }),
        )