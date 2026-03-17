VATSIM_DATA_URL = "https://data.vatsim.net/v3/vatsim-data.json"
CDM_DATA_URL = "https://viff-system.network"

def get_vatsim_data():
    """Fetch VATSIM data once."""
    return fetchJson(VATSIM_DATA_URL, timeout=5, etag=True)


def get_pilot_info(cid):
    """Return pilot info or None if offline."""

    if not cid:
        return None

    data = get_vatsim_data()

    if not data:
        return None

    cid_str = str(cid)

    for pilot in data.get("pilots", []):
        if str(pilot.get("cid")) == cid_str:

            return {
                "callsign": pilot.get("callsign"),
                "altitude": pilot.get("altitude"),
                "groundspeed": pilot.get("groundspeed"),
            }

    return None


def get_aircraft_atfm_status(callsign):

    return fetchJson(
        CDM_DATA_URL + f"/ifps/callsign?callsign={callsign}",
        timeout=5
    )

def format_time(time):
    if not time or len(time) != 6:
        return ''
    return f"{time[:4]}"



def poll_cdm(cid, stop_flag, on_update=None, on_event=None):
    """Poll CDM data every 30s."""

    last_atfcm_status = None  

    while not stop_flag[0]:

        try:
            pilot_info = get_pilot_info(cid)
            if not pilot_info:
                wait(30000)
                break

            data = get_aircraft_atfm_status(pilot_info.get("callsign"))
            if not data:
                wait(30000)
                break

            cdm_data = data.get("cdmData")
            
            if isinstance(cdm_data, dict):

                dep_info = data.get("depInfo", "")
                rwy, sid = (dep_info.split("/", 1) + [""])[:2]

                data["formatted"] = {
                    "tobt": format_time(cdm_data.get("tobt")),
                    "tsat": format_time(cdm_data.get("tsat")),
                    "ttot": format_time(cdm_data.get("ttot")),
                    "ctot": cdm_data.get("ctot"),
                    "runway": rwy,
                    "sid": sid
                }

                current_status = data.get("atfcmStatus")

                if current_status != last_atfcm_status:
                    if on_event:
                        on_event(data, last_atfcm_status, current_status)

                    last_atfcm_status = current_status  

                if on_update:
                    on_update(data)
        except Exception as e:
            print(f"CDM polling error: {e}")

        wait(30000)