# CDM 2 VDGS Integration

This repository provides a Python-based integration for polling [**CDM (Collaborative Decision Making)**](https://github.com/rpuig2001/CDM) data and allowing updates to a GSX VDGS interface with real-time ATFCM status changes.

---

## Features

* Fetches live **VATSIM pilot data**.
* Polls aircraft **ATFCM status** every 30 seconds.
* Detects changes in **ATFCM status** and triggers custom reactions.
* Async-friendly — integrates with airport enter/exit hooks.

---

## Installation

1. Clone this repository into your GSX/Couatl scripts directory:

```bash
git clone https://github.com/FabioMike06/cdm2gsx.git
```

2. Copy cdm_utils.py inside your GSX installation
```
%appdata%\Roaming\virtuali\Handlers\lib
```
Create the folder if not already present ^^

3. Create handler_storage.ini inside Handlers folder (if not already present) and add your cid as variable
```
[handlers]
cid = 123456
```
---

## Usage

### Library (`cdm_utils.py`)

The library provides core functions:

* `get_vatsim_data()` — Fetch VATSIM data snapshot.
* `get_pilot_info(cid)` — Returns pilot info by CID.
* `get_aircraft_atfm_status(callsign)` — Returns CDM/ATFM data.
* `poll_cdm(cid, stop_flag, on_update=None, on_event=None)` — Async polling function with:

  * `on_update(data)` callback — called every poll to update UI.
  * `on_event(data, old_status, new_status)` callback — called only on ATFCM status change.

---

### Main Script Example

```python
CDM = require("cdm_utils")
_stop_poll = [False]

# UI update callback
def cdm_update(data):
    fmt = data.get("formatted", {})
    cs = data.get("callsign", "")
    print(f"CDM Update - TOBT: {fmt.get('tobt')}, TSAT: {fmt.get('tsat')}, TTOT: {fmt.get('ttot')}, CTOT: {fmt.get('ctot')}, SID: {fmt.get('sid')}")

# Status change callback
def on_status_change(data, old, new):
    print(f"ATFCM changed {old} → {new}")
    if new.startswith("FLS-"):
        print("Flight suspended.")
    elif new == "SAM":
        print("Slot allocated.")
    elif new == "SRM":
        print("Slot revised.")
    elif new == "SLC":
        print("Slot cancelled.")

# Airport enter hook
def onEnterAirport(self):
    cid = getGlobalPersistentVariable("cid")
    if not cid:
        print("No CID found. Cannot poll CDM data.")
        return

    # Clear old VDGS variables
    for var in ["tobt", "tsat", "ttot", "ctot", "sid"]:
        setVdgsVariable(var, "")

    _stop_poll[0] = False

    def poll():
        print("Starting CDM polling...")
        CDM.poll_cdm(cid, _stop_poll, cdm_update, on_status_change)

    runAsync(poll)

# Airport exit hook
def onExitAirport(self):
    print("Stopping CDM polling...")
    _stop_poll[0] = True
```