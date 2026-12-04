"""Send configured Home Assistant notifications for successful list additions."""

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .const import CONF_NOTIFICATION_SERVICE, CONF_NOTIFICATION_TARGETS

_LOGGER = logging.getLogger(__name__)


def notification_targets(entry: ConfigEntry) -> list[str]:
    """Read selected targets, falling back to the single action from version 0.1.18."""
    if CONF_NOTIFICATION_TARGETS in entry.options:
        return list(entry.options[CONF_NOTIFICATION_TARGETS])

    legacy = entry.options.get(CONF_NOTIFICATION_SERVICE)
    return [legacy.removeprefix("notify.")] if legacy else []


async def async_notify_item_added(
    hass: HomeAssistant,
    entry: ConfigEntry,
    name: str,
    count: int,
    *,
    store_name: str = "",
    price: str = "",
) -> None:
    """Notify selected targets without failing a completed list write."""
    details = " · ".join(filter(None, (f"{count}× {name}", store_name, price)))
    for target in notification_targets(entry):
        try:
            if target.startswith("notify."):
                await hass.services.async_call(
                    "notify", "send_message", {"message": details},
                    target={"entity_id": target}, blocking=False,
                )
            else:
                await hass.services.async_call(
                    "notify", target, {"title": "Vare tilføjet", "message": details},
                    blocking=False,
                )
        except (HomeAssistantError, TimeoutError, OSError) as err:
            _LOGGER.warning("Could not send shopping list notification to %s: %s", target, err)
