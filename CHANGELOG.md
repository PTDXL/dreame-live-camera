# 0.3.1-mova.1 (experimental fork)

- Optional MOVA Local transport (options `mova_url`, `robot_ip`): for a robot that runs on the MOVA Local
  add-on instead of the vendor cloud. Camera status and monitor start/stop go to the add-on's
  `/api/linkvisual/*` routes (fork branch `linkvisual-monitor`); the add-on verifies the PIN and keeps the
  monitor alive. Cloud identity, stream query, signaling and the LAN receiver are unchanged.
- New setup choice "On the MOVA Local add-on": the integration logs in to the Dreame account itself
  (client vendored from Tasshack/dreame-vacuum, MIT, `dreame_cloud.py`), so the dreame_vacuum integration is
  not needed. The account is used only for the Alibaba auth code and the LinkVisual channel.
- Without `mova_url` the integration behaves as 0.3.1.

# 0.3.1

- Complete LAN startup with the native SDK's separate start-play request after
  the typed connection start. A repeated typed start is not equivalent.
- Fix connections that authenticate and acknowledge startup but deliver no video.
- Keep automatic relay fallback, session limits, existing settings and entity IDs.
- Restart Home Assistant after installing this update.

# 0.3.0

- Prefer direct LAN video and automatically try the cloud relay if LAN signaling,
  media or decoding fails, including a connection that produces no first frame.
- Close the failed receiver and decoder before switching transports. Retain the
  original session limit, viewer cleanup and protection of a phone-owned session.
- Report `cloud_relay`, relay byte counts and a safe fallback reason in camera
  attributes. Signed URLs, PINs and video are never logged or saved.
- Restart Home Assistant after installing this update. Existing settings and
  entity IDs are preserved.

# 0.2.1

- Fix shutdown cleanup running on the wrong thread by registering an async Home Assistant stop listener.
- Await the existing camera cleanup without starting a camera session or changing entity IDs.
- Restart Home Assistant after installing this update. Existing settings are preserved.
