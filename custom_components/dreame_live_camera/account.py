"""Own Dreame account login, for a robot on MOVA Local without the dreame_vacuum integration.

The account is used only to get the Alibaba video auth code and the robot's LinkVisual channel. It never
sends robot commands: those go to the MOVA Local add-on. All functions here block; run them in the executor.
"""
from .dreame_cloud import DreameVacuumDreameHomeCloudProtocol

COUNTRIES = ["eu", "us", "cn", "sg", "ru", "kr", "i2"]


class AccountError(Exception):
    """Login or device lookup failed; the message is a config-flow error key."""


def records(cloud):
    devices = cloud.get_devices()
    return list(((devices or {}).get("page") or {}).get("records") or [])


def connect(username, password, country, did=None, model=None):
    """Log in and select the robot. Returns the cloud object with _did and _stream_key set."""
    cloud = DreameVacuumDreameHomeCloudProtocol(username, password, "dreame", country)
    if not cloud.login():
        raise AccountError("auth_failed" if cloud.auth_failed else "cannot_connect")
    found = [d for d in records(cloud) if ".vacuum." in str(d.get("model"))
             and (did is None or str(d.get("did")) == str(did))
             and (not model or d.get("model") == model)]
    if not found:
        raise AccountError("no_device")
    cloud._did = str(found[0]["did"])
    if not cloud.get_device_info() and not cloud._stream_key:
        raise AccountError("cannot_connect")
    if not cloud._stream_key:
        raise AccountError("no_channel")
    return cloud, found[0]
