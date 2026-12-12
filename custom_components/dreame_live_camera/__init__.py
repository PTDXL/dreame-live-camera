"""Independent live-camera companion for Dreame Vacuum."""
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.exceptions import ConfigEntryError, ConfigEntryNotReady
from homeassistant.helpers import entity_registry as er

from .account import AccountError, connect
from .manager import LiveCamera

DOMAIN = "dreame_live_camera"


async def own_account(hass, entry):
    """Robot on MOVA Local: log in with the entry's own Dreame account."""
    data = entry.data
    try:
        cloud, _ = await hass.async_add_executor_job(
            connect, data["dreame_username"], data["dreame_password"], data["country"], data["did"])
    except AccountError as error:
        if str(error) == "auth_failed":
            raise ConfigEntryError("Dreame login refused; remove and re-add the camera") from None
        raise ConfigEntryNotReady(f"Dreame account not ready: {error}") from None
    return cloud


async def async_setup_entry(hass, entry):
    if "dreame_username" in entry.data:
        cloud = await own_account(hass, entry)
    else:
        vacuum = er.async_get(hass).async_get(entry.data["vacuum_entity_id"])
        if not vacuum or vacuum.platform != "dreame_vacuum":
            raise ConfigEntryNotReady("Configured Dreame vacuum is not available")
        coordinator = hass.data.get("dreame_vacuum", {}).get(vacuum.config_entry_id)
        device = getattr(coordinator, "_device", None)
        cloud = getattr(getattr(device, "_protocol", None), "cloud", None)
        if cloud is None or not getattr(cloud, "logged_in", False):
            raise ConfigEntryNotReady("Dreame/MOVA cloud connection is not ready")
    option = lambda key, default: entry.options.get(key, entry.data.get(key, default))
    manager = LiveCamera(hass, cloud, option("pin", ""), option("max_duration", 120),
                         mova_url=option("mova_url", ""), robot_ip=option("robot_ip", ""))
    entry.runtime_data = manager

    async def async_stop_camera(event):
        """Await cleanup on HA's event loop during shutdown."""
        await manager.async_stop()

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, async_stop_camera))
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    await hass.config_entries.async_forward_entry_setups(entry, ["camera", "button"])
    return True


async def async_reload_entry(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    await entry.runtime_data.async_stop()
    return await hass.config_entries.async_unload_platforms(entry, ["camera", "button"])
