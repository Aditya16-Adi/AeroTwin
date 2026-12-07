"""A fake flight: throttle vs time, and when a fault starts."""

FLIGHT_SECONDS = 1500


def get_throttle(t):
    if t < 60:
        return 0          # idle / taxi
    elif t < 300:
        return 100        # take-off and climb (4 min, under the 5 min limit)
    elif t < 1200:
        return 88         # cruise, about 5000 rpm (about 75% power)
    elif t < 1320:
        return 40         # descent
    else:
        return 0          # idle after landing


def get_fault(t, fault_name=None, start=600):
    """Return the active fault name at time t (None before the start time)."""
    if fault_name is not None and t >= start:
        return fault_name
    return None