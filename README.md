# DuepiRemoteHA

<p align="center">
  <img src="custom_components/duepi/brand/icon.png" alt="Duepi pellet stove icon" width="160">
</p>

Control a Duepi pellet stove from Home Assistant, either through the [dpremoteiot.com](https://dpremoteiot.com) cloud API or through the Duepi relay server used by the MyDPRemote app.

**Version 2.1.0** improves relay reply handling, recognises eco stand-by and additional ignition/shutdown phases, and supports Home Assistant's native climate temperature API. Upgrading from 2.0.0 requires no configuration change; restart Home Assistant after installing the update.

## Features

- **Two transports** — dpremoteiot.com account, or the Duepi relay (no account needed, reads the stove's real running power, fumes temperature, phase and error code)
- **Native Climate entity** — full HVAC control with temperature and power level, using the stove's built-in temperature sensor
- **Auto-login** — authenticates with email/password, auto-renews the session when it expires (no more manual cookie extraction!)
- **Automatic stove discovery** — sign in and select a stove without hunting for its device ID
- **Config flow UI** — set up entirely from the Home Assistant UI (Settings → Add Integration)
- **Eco and Comfort presets** — switch temperature and power together from the climate entity
- **Rich diagnostics** — alarms, problem state, last-seen time, operating hours, and estimated pellet use
- **HACS compatible** — install easily via HACS custom repository
- **Reauth flow** — automatically prompts for new credentials if authentication fails
- **Diagnostics** — built-in diagnostic dump for troubleshooting

## Prerequisites

- A Duepi Remote Wifi module connected to your stove.
  Examples: [poelediscount.com](https://www.poelediscount.com/modules-wifi-et-thermostats-connectes/3320-module-wifi-duepi-interstoves.html), [lafrancaisedupoele.fr](https://www.lafrancaisedupoele.fr/accueil/481-module-wi-fi-duepi.html)
- For the **cloud** transport: an account on [dpremoteiot.com](https://dpremoteiot.com) with your stove added.
- For the **Duepi relay** transport: the module's device code (printed on the module label) and the relay server and port shown in the MyDPRemote app settings (for example `duepiwebserver4.com`, port `3000`; each module may use a different server).
- Home Assistant 2024.6.0 or later.

On Home Assistant 2026.11 and later, the climate entity uses the `native_*` temperature properties when the climate base class provides them. Older versions keep the previous temperature properties; the minimum supported Home Assistant version is unchanged.

## Installation

### Via HACS (recommended)

[HACS](https://hacs.xyz/) (Home Assistant Community Store) is the easiest way to install custom integrations.

> **Don't have HACS yet?** Follow the [official HACS installation guide](https://hacs.xyz/docs/use/) first.

1. In Home Assistant, go to **HACS → Integrations**.
2. Click the **⋮** (3-dot menu) in the top-right corner → **Custom repositories**.
3. In the dialog that opens:
   - **Repository:** `https://github.com/FlorianCasse/DuepiRemoteHA`
   - **Category:** select **Integration**
   - Click **Add**.
4. Close the dialog. Search for **Duepi Pellet Stove** in the HACS integration list.
5. Click **Download** and confirm.
6. **Restart Home Assistant** (Settings → System → Restart).

### Manual installation

Use this method if you don't want to use HACS.

1. Download or clone this repository.
2. Copy the entire `custom_components/duepi/` folder into your Home Assistant configuration directory:
   ```
   <your HA config>/
   └── custom_components/
       └── duepi/
           ├── __init__.py
           ├── manifest.json
           ├── api.py
           ├── climate.py
           ├── ...
   ```
   > **Tip:** The HA config directory is `/homeassistant/` on Home Assistant OS 17+, `/config/` on older HA OS/Supervised, or `~/.homeassistant/` for Core installations.
3. **Restart Home Assistant** (Settings → System → Restart).

## Setup

Once the integration is installed and HA has restarted:

### Step 1 — Add the integration

1. Go to **Settings → Devices & Services**.
2. Click **+ Add Integration** (bottom-right).
3. Search for **Duepi Pellet Stove** and select it.
4. Choose how Home Assistant reaches the stove: **dpremoteiot.com account** or **Duepi relay**.

**dpremoteiot.com account**

1. Enter your dpremoteiot.com email and password.
2. Select the stove discovered on your account. Selection is shown even when the account contains only one stove.
3. Click **Submit**. A new **Duepi Pellet Stove** device appears with all its entities.

If the dashboard format prevents automatic discovery, the flow falls back to a manual **Device ID** field. Existing installations keep their current device ID and do not need to be reconfigured.

> **Authentication failed?** Double-check your email and password. Make sure you can log in to [dpremoteiot.com](https://dpremoteiot.com) with the same credentials in a browser.

**Duepi relay**

1. Enter the relay server and port from the MyDPRemote app settings, and the device code from the module label (4 to 32 letters or digits).
2. Click **Submit**. Home Assistant reads the stove once to check the code, then creates the device.

The device code stays in the Home Assistant configuration; it is never logged and is redacted from diagnostics. "The stove did not answer with this device code" most often means the code is wrong (a corrupted reply gives the same message); "Cannot reach the Duepi relay" most often means the server or port is wrong (a timeout, a dropped connection or an unreadable reply gives the same message, so retry once before changing the settings).

### Step 2 — Configure options (optional)

1. Go to **Settings → Devices & Services → Duepi Pellet Stove**.
2. Click **Configure**.

| Option | Default | Description |
|---|---|---|
| Update interval | 30s | How often to poll the stove state (min: 30s) |
| Comfort/default power | 1 | Power level used for Comfort and normal turn-on (1-5) |
| Comfort/default temperature | 25°C | Temperature used for Comfort and normal turn-on (5-40°C) |
| Eco power | 1 | Power level used by the Eco preset (1-5) |
| Eco temperature | 18°C | Temperature used by the Eco preset (5-40°C) |
| Pellet rate at power 1 | 0.6 kg/h | Estimated minimum consumption rate (0-10 kg/h) |
| Pellet rate at power 5 | 1.8 kg/h | Estimated maximum consumption rate (0-10 kg/h) |

The minimum pellet rate must not exceed the maximum. Changing any option reloads the integration automatically.

## Entities

All entities are grouped under a single **Duepi Pellet Stove** device:

| Entity | Type | Description |
|---|---|---|
| Duepi Pellet Stove | Climate | Main control — HVAC mode, target temperature, power 1-5, and Eco/Comfort presets |
| Room temperature | Sensor | Current room temperature from the stove's built-in sensor (°C) |
| Power level | Sensor | Current working power level (1-5) |
| Status | Sensor | Status text (Heating, Idle, Standby, Off...) |
| Set temperature | Sensor | Current target temperature (°C) |
| Online | Binary sensor | Whether the stove is reachable through its transport (dpremoteiot.com or the Duepi relay) |
| Problem | Binary sensor | Active when an alarm field or alarm/error status is reported |
| Alarm | Sensor | Cloud alarm text/code, or `E<code>` from the relay error code; disabled by default because fields vary by stove |
| Last seen | Sensor | Last UTC time the cloud explicitly reported the stove online, or the relay last read it |
| Operating hours | Sensor | Restored cumulative time while the stove has a flame (relay eco stand-by excluded) |
| Pellet consumption (estimated) | Sensor | Restored consumption estimate based on runtime and power, disabled by default |
| Power level | Number | Slider to adjust power level (1-5) |
| Real power | Sensor | *Relay only.* Power level the stove actually runs at, as shown on the stove display (0 when off); it modulates below the setting |
| Power setting | Sensor | *Relay only.* Power level set on the stove (panel, MyDPRemote or Home Assistant) |
| Fumes temperature | Sensor | *Relay only.* Flue gas temperature (°C) |
| Phase code | Sensor | *Relay only, diagnostic.* Raw operating phase reported by the stove |
| Error code | Sensor | *Relay only, diagnostic.* Raw stove error code (0 = none) |

With the relay transport, the **Power level** slider, sensor and presets follow the stove's own power setting, including changes made on the panel; **Real power** shows the level it runs at. Right after each brazier cleaning (about every 30 minutes) the stove restarts at power 1 for a few seconds before returning to its setting.

The stove does not report its target temperature to the relay, so the thermostat shows the last target set from Home Assistant (initially the **Comfort/default temperature** option). This value is kept in memory only: after a Home Assistant restart, an integration reload or an option change, it returns to the Comfort/default temperature and a target waiting to be sent is dropped. A target changed on the stove panel is not visible in Home Assistant.

This is why Home Assistant and MyDPRemote can disagree (issue #19: 25 °C in Home Assistant, 20 °C in MyDPRemote): the 25 °C is the Comfort/default option, not a value read from the stove. Likewise the **Power setting** is read from the stove's power-setting register (RD3000), whereas MyDPRemote may show the last level it sent itself; this explanation of the power mismatch is not verified. One Kalor Redonda 10 in eco stand-by reported setting 1 while MyDPRemote showed 5/5. Home Assistant does not read the registers that echo the last remote command (RC5000/RC6000), because they do not follow panel changes. If the two keep disagreeing once the stove is back in stable heating, please report the **Power setting** and **Phase code** values.

**Relay phases** — ignition, shutdown and stand-by are mapped by family (the high byte); off, heating and cleaning use exact codes:

| Phase code | Shown as | Climate | Power / target changes |
|---|---|---|---|
| 0 | Off | off | power refused; target held for a Home Assistant start (turn on ignites; see Safety) |
| 0x01xx (257-261…) | Ignition | heat, heating | power refused; a target set now is sent once heating only within an hour of a start from Home Assistant, otherwise held for the next Home Assistant start (see Safety) |
| 0x0201 (513) | Heating | heat, heating | allowed only with real power ≥ 1 and no safety guard active (see Safety) |
| 0x0200, 0x0401 (512, 1025) | Cleaning | heat, heating | power refused; target held until heating |
| 0x08xx (2049…) | Shutdown | off | power refused; target held for a Home Assistant start |
| 0x10xx (4097-4099 observed) | Standby (eco stand-by) | heat, idle | power refused; target held until heating, including through a re-ignition |
| any other | Phase N | heat, heating | power refused; target held until stable heating (subject to Safety) |

### Eco stand-by (Duepi relay)

In **eco stand-by** the stove is in service with the flame out and restarts heating by itself when the room cools down, so Home Assistant shows it on (heat mode) and idle; operating hours and estimated pellet use do not count it. This operating phase is separate from the **Eco preset**, which selects a configured temperature and power.

- **Turn on** sends no write command and reports "The stove is already on, in eco stand-by…".
- **Power changes and Eco/Comfort presets** are refused while the stove reads as stand-by.
- **Target temperature** changes are held until stable heating resumes, including through an automatic re-ignition. A target changed during that re-ignition instead (phase 0x01xx, no start from Home Assistant in the last hour) follows the ignition rule in the table: it waits for the next start from Home Assistant; set it during stand-by or once heating instead.
- **Turn off** sends the off command and drops any queued target. Power changes stay locked until a poll sees off or shutdown, or the 10-minute lock expires. **Complete shutdown from stand-by is not confirmed on the Kalor Redonda 10.**

The cloud can briefly report a healthy stove offline during its periodic heartbeat.
The integration waits 120 seconds before publishing a disconnect, while restoring
connectivity immediately on the next online report.

## Migration from Script-Based Setup

If you were using the previous `stoveOnOff.py` + `command_line` setup, an interactive migration script is provided to guide you through the process.

### Migration script

The script can run **locally on your HA instance** or **remotely from your computer via SSH**.

#### Local execution

If you have direct access to the HA terminal (SSH add-on, console, etc.), first copy `migrate.py` from the root of this repository to `/config/scripts/` (neither installation method above installs it), then run:

```bash
python3 /config/scripts/migrate.py
```

#### Remote execution via SSH

Run the script from your computer — it connects to HA via SSH and performs all operations remotely:

```bash
# Basic usage (default SSH port 22):
python3 migrate.py --ssh root@homeassistant

# With a custom SSH port (e.g. Home Assistant OS uses port 22222):
python3 migrate.py --ssh root@192.168.1.100 --port 22222

# With a specific SSH key:
python3 migrate.py --ssh root@homeassistant --key ~/.ssh/ha_key

# Non-interactive mode (auto-confirm backup/removal, useful for scripting):
python3 migrate.py --ssh root@homeassistant --no-interactive

# Custom HA config directory (default is /config):
python3 migrate.py --ssh root@homeassistant --config /home/homeassistant/.homeassistant

# Rollback — restore old files and remove the custom integration:
python3 migrate.py --rollback
python3 migrate.py --rollback --ssh root@homeassistant
```

#### Script options

| Option | Default | Description |
|---|---|---|
| `--ssh USER@HOST` | *(local)* | SSH destination for remote execution |
| `--port PORT` | `22` | SSH port (HA OS typically uses `22222`) |
| `--key PATH` | *(none)* | Path to SSH private key file |
| `--config PATH` | `/config` | HA config directory on the target machine |
| `--rollback` | *(off)* | Restore old files from backup and remove the custom integration |
| `--no-interactive` | *(off)* | Skip confirmation prompts (auto-yes) |

#### What the script does

1. **Detects** the old installation (`stoveOnOff.py` and `.env` in `/config/scripts/`)
2. **Reads** your old `.env` to extract the Device ID and default settings
3. **Scans** `configuration.yaml` for `command_line` and `generic_thermostat` entries to remove
4. **Checks** if the new `custom_components/duepi` integration is already installed
5. **Backs up** old files to `/config/duepi_migration_backup/` then removes them
6. **Prints** step-by-step instructions to finish the migration in the HA UI

#### Example output

```
============================================================
  Duepi Pellet Stove — Migration Script
============================================================
  Mode: SSH remote → root@192.168.1.100
  HA config: /config

[Step 1] Detecting old installation
  ✓ Found old script: /config/scripts/stoveOnOff.py
  ✓ Found old .env: /config/scripts/.env

[Step 2] Reading old credentials
  ✓ Device ID: a1b2c3d4e5f6...
  ✓ Session cookie found (will NOT be migrated — new integration uses email/password)
  ✓ Default power: 5
  ✓ Default temperature: 25°C

[Step 3] Scanning configuration.yaml for old entries
  ⚠ Found command_line references to stoveOnOff.py:
      command_on: "python3 /config/scripts/stoveOnOff.py on"
      command_off: "python3 /config/scripts/stoveOnOff.py off"
      command_state: "python3 /config/scripts/stoveOnOff.py status"
  ✓ No generic_thermostat stove entries found

[Step 4] Checking new custom integration
  ✓ New integration already installed at custom_components/duepi/

[Step 5] Backup and cleanup
  ✓ Backed up: /config/scripts/stoveOnOff.py → /config/duepi_migration_backup/
  ✓ Backed up: /config/scripts/.env → /config/duepi_migration_backup/
  ✓ Removed: /config/scripts/stoveOnOff.py
  ✓ Removed: /config/scripts/.env

[Step 6] Next steps
  ...
```

### Rollback

If the new integration doesn't work as expected, you can rollback to the old script-based setup:

```bash
# Locally:
python3 migrate.py --rollback

# Or via SSH:
python3 migrate.py --rollback --ssh root@homeassistant
```

The rollback will:
1. Restore `stoveOnOff.py` and `.env` from the backup to `/config/scripts/`
2. Remove the `custom_components/duepi/` integration
3. Clean up the backup directory
4. Print instructions to re-add old YAML configuration and restart HA

> **Note:** The rollback only restores the script files. You will need to manually re-add the `command_line` and `generic_thermostat` entries to your `configuration.yaml` (see the `legacy/` folder for reference configs).

### Manual migration

If you prefer to migrate manually without the script:

1. Install the custom integration (see [Installation](#installation)).
2. Remove from your `configuration.yaml`:
   - The `command_line` switch and sensor entries referencing `stoveOnOff.py`
   - The `generic_thermostat` climate entry (if used)
3. Restart Home Assistant.
4. Add the integration via the UI, choose **dpremoteiot.com account**, and enter your dpremoteiot.com **email and password**.
5. Delete `/config/scripts/stoveOnOff.py` and `/config/scripts/.env`.
6. Update any automations using the entity mapping below.

### Entity mapping (old → new)

| Old entity | New entity |
|---|---|
| `switch.pellet_stove` | `climate.duepi_pellet_stove` |
| `sensor.pellet_stove_info` (room_temperature) | `sensor.duepi_pellet_stove_room_temperature` |
| `sensor.pellet_stove_info` (working_power) | `sensor.duepi_pellet_stove_power_level` |
| `sensor.pellet_stove_info` (status_text) | `sensor.duepi_pellet_stove_status` |
| `sensor.pellet_stove_info` (online) | `binary_sensor.duepi_pellet_stove_online` |

The old script files are preserved in the `legacy/` folder of this repository for reference.

## Safety (Duepi relay)

On the Duepi module, a power command sent to a stopped stove starts the ignition. The relay transport therefore:

- starts the stove only from an explicit **turn on** (climate on / HVAC mode heat), and only when the stove reads as off, with no error code and no running power; a second start is refused for one minute, even if the first one's answer was lost ("The stove cannot be started now…"); presets and power changes never ignite it;
- after a turn off from Home Assistant, refuses power changes until the stove is seen off or shutting down (10 minutes at most), so a late command cannot cancel the shutdown;
- for one minute after the integration is loaded or reloaded, refuses starts and power changes (the safety state above is kept in memory only);
- before changing the power, reads the phase and the real power in the same connection and refuses the command unless the stove is in stable heating ("The stove is not heating…"); a target temperature set while the stove is not in stable heating is held back and sent once it is;
- never sends the target temperature to a stopped stove: on turn on it sends only the power command, then sends the target once the stove reaches stable heating, if it does so within an hour of that start. A target set while the stove is off is never sent to a stove started from its panel or MyDPRemote, which keeps its own target; a start from Home Assistant sends the default (Comfort) or preset target instead. A target changed while a stove started from Home Assistant is still igniting (within an hour of that start) is sent once it reaches stable heating. The stove does not acknowledge a target temperature in a verifiable way, so Home Assistant cannot confirm it was applied;
- in eco stand-by (phase 0x10xx), sends no power command at all: a turn on is answered "already on", power changes and presets are refused, a target is held until the stove is back in stable heating; a turn off sends the off command;
- only sends a fixed list of commands (power 1-5, off, target temperature).

One risk remains: if someone stops the stove from its panel or from MyDPRemote in the fraction of a second between that check and the command, the command can restart it. Home Assistant cannot rule this out; avoid changing the power from two places at the same moment.

The Duepi protocol sends the device code unencrypted to the relay at each connection, and the encryption key is derived from that code. Anyone who sees the code (on the module label, on the network path, or the relay operator) can control the stove, including starting it, and the safety checks above trust what the relay reports. Treat the device code like a password.

## Troubleshooting

To enable debug logs, add the following to your `configuration.yaml`:

```yaml
logger:
  default: warning
  logs:
    custom_components.duepi: debug
```

Restart Home Assistant and view the logs:

- **From the HA OS terminal:** `docker logs homeassistant 2>&1 | grep -i duepi`
- **From Studio Code Server / File Editor:** open the `home-assistant.log` file

> **Note:** The **Settings → System → Logs** page only shows warnings and errors. Debug/info logs are only visible in the full log file or via `docker logs`.

With the Duepi relay transport:

- **The stove became unavailable after its device code or relay server changed** — a relay entry cannot be edited yet. Delete the entry in **Settings → Devices & Services → Duepi Pellet Stove**, then add it again with the new code, server and port.
- **"The Duepi relay is busy; try again"** — another poll or command was still talking to the relay. Wait a few seconds and try again.

## Known Limitations

- **Power level may be ignored on startup** — some stove models always start at a fixed power level regardless of the `settedPower` value. When the stove is turned on from Home Assistant, the integration re-sends the desired power once, when the stove first reports nominal heating, so the configured level applies after ignition. Stoves started from their panel or the vendor app are left alone. This only applies to the cloud transport: the relay reads the real power, so it does not need the re-send.
- **Cloud dependency** — both transports require internet connectivity: dpremoteiot.com for the cloud transport, the Duepi relay server for the relay transport. Neither talks to the stove over the local network.
- **Relay phases** — phase codes were reported on three stoves (see the table in *Entities*): off, ignition, stable heating, brazier cleaning, shutdown (shown as off while it cools down) and eco stand-by. Any other code shows as "Phase N": the climate entity shows heat/heating, but the relay refuses power writes and holds targets until stable heating and the safety guards allow them. Please report the phase codes your stove goes through, especially on Hydro models.
- **Off from eco stand-by** — the off command sent in stand-by is expected to stop the stove completely, as it does from heating; complete shutdown from stand-by is **not confirmed on the Kalor Redonda 10**.
- **Relay reply limits** — up to 512 stray bytes without a frame start are discarded per reply. The whole wait for that reply, including skipped cleartext frames, is capped at 4 seconds; a slower reply or excess stray bytes makes the poll fail. The next scheduled poll retries.
- **Relay and MyDPRemote** — Home Assistant opens a short connection to the relay at each poll (about 1 s every 30 s). Whether MyDPRemote keeps working at the same time has not been confirmed yet; please report it.
- **No relay reconfigure step** — the server, port and device code of a relay entry cannot be changed in place; delete and re-add the entry.
- **HTML scraping fallback** — state detection primarily uses JSON data embedded in the dashboard HTML, with regex parsing as a fallback. If dpremoteiot.com changes their layout, the integration may need updating.
- **Estimated pellet use** — consumption is calculated from configured rates and observed power, not measured by the stove. Gaps are capped to avoid counting through long outages or restarts.
