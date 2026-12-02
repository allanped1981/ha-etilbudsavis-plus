"""Send configured Home Assistant notifications for successful list additions."""

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .const import CONF_NOTIFICATION_SERVICE

_LOGGER = logging.getLogger(__name__)


async def async_notify_item_added(
    hass: HomeAssistant,
    entry: ConfigEntry,
    name: str,
    count: int,
    *,
    store_name: str = "",
    price: str = "",
) -> None:
    """Notify the configured target without failing a completed list write."""
    service = entry.options.get(CONF_NOTIFICATION_SERVICE)
    if not service:
        return

    details = " · ".join(filter(None, (f"{count}× {name}", store_name, price)))
    try:
        await hass.services.async_call(
            "notify", service, {"title": "Vare tilføjet", "message": details}, blocking=False
        )
    except (HomeAssistantError, TimeoutError, OSError) as err:
        _LOGGER.warning("Could not send shopping list notification via notify.%s: %s", service, err)
