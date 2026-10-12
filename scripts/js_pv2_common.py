"""Shared paths for the place-v2 rip trial (pcb-wwkg). Informational."""
BOARDS = {  # board: (set, connections, open a, open b, state0_s a, state0_s b)
    "DasBlinkinput_Das_Blinkinput": ("pool31", 72, 2, 2, 93.6, 94.7),
    "LED_port-status_LED_port-status": ("b6", 40, 16, 16, 47.1, 47.3),
    "LiPoSensor_lipo_sensor": ("pool31", 72, 7, 8, 73.2, 62.1),
    "NavigationThing_NavigationThing": ("b6", 90, 4, 4, 67.6, 67.1),
    "ThinkerShield_ThinkerShield": ("b6", 75, 1, 3, 62.8, 68.0),
    "WeatherSpot_Weather_station_unit": ("b6", 94, 7, 7, 120.1, 114.6),
    "fan_controller_fan_controller": ("pool31", 115, 1, 1, 67.1, 68.2),
    "shutter_Shutter_V4": ("pool31", 58, 1, 1, 27.1, 27.3),
}
FOLDERS = {("pool31", "a"): "runs/builder/pool-v2-route", ("pool31", "b"): "runs/builder/pool-v2-route-b",
           ("b6", "a"): "runs/builder/pool-v2-b6/v4", ("b6", "b"): "runs/builder/pool-v2-b6/v4b"}


def wd(board, route):
    return f"{FOLDERS[(BOARDS[board][0], route)]}/{board}/wd"


def word(rows):
    """rows: dicts board, connections, s0, fin (None = no legal final board). -> (word, completed, reach)."""
    reach, completed, closed_any = 0.0, 0, False
    for r in rows:
        fin = r["fin"] if r["fin"] is not None else r["s0"]
        c = max(0, r["s0"] - fin)
        closed_any = closed_any or c > 0
        reach += c / r["connections"] / 35
        if r["s0"] > 0 and fin == 0 and not r["board"].startswith("DasBlinkinput"):
            completed += 1
    if completed >= 2 or reach >= .005:
        return "CLOSES", completed, reach
    return ("CLOSES-SMALL" if closed_any else "NO-CLOSE"), completed, reach
