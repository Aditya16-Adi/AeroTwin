"""Fault models for AeroTwin.

A fault does NOT change a sensor reading directly. It changes a hidden health
variable inside the engine (cooling efficiency, oil leak, cooler blockage),
and the normal engine equations then produce the symptoms.
Faults are gradual: the health variable drifts a little every second.

To add a new fault:
    1. add its name to FAULTS
    2. add a health variable in FaultState.reset()
    3. make it drift in FaultState.update()
    4. use the variable in the right place in engine.py
    5. add a line to FAULT_INFO (used later by the detection code)
"""

FAULTS = (None, "oil_leak", "overheat", "oil_cooler_block")

# ---- TUNING VALUES (chosen so each fault shows up within a ~25 min flight) ----
OIL_LEAK_SPEED = 0.0025      # leak factor drops from 1.0 toward its floor
OIL_LEAK_FLOOR = 0.20
OVERHEAT_SPEED = 0.002       # cooling efficiency drops toward its floor
OVERHEAT_FLOOR = 0.50
COOLER_BLOCK_SPEED = 0.004   # oil cooler blockage grows from 0 toward 1

# What each fault should look like in the sensors (for detection, report, PPT)
FAULT_INFO = {
    "oil_leak": {
        "cause": "Cracked oil line or loose fitting",
        "symptom": "Oil pressure drifts down; oil temp rises slightly",
        "main_sensor": "oil_press",
    },
    "overheat": {
        "cause": "Cooling loss (blocked radiator, low coolant)",
        "symptom": "CHT and oil temp climb past their limits",
        "main_sensor": "cht",
    },
    "oil_cooler_block": {
        "cause": "Debris in the oil cooler",
        "symptom": "Oil temp rises faster than CHT",
        "main_sensor": "oil_temp",
    },
}


class FaultState:
    """Holds the hidden health variables and the currently active fault."""

    def __init__(self):
        self.fault = None
        self.reset()

    def reset(self):
        """Back to a healthy engine."""
        self.leak_factor = 1.0       # 1.0 = healthy oil system
        self.cooling_eff = 1.0       # 1.0 = healthy cooling
        self.cooler_block = 0.0      # 0.0 = clean oil cooler

    def set(self, name):
        if name not in FAULTS:
            raise ValueError(f"Unknown fault {name!r}. Use one of {FAULTS}")
        self.fault = name
        if name is None:             # repaired
            self.reset()

    def update(self):
        """Advance the active fault by one second."""
        if self.fault == "oil_leak":
            self.leak_factor = max(OIL_LEAK_FLOOR, self.leak_factor - OIL_LEAK_SPEED)
        elif self.fault == "overheat":
            self.cooling_eff = max(OVERHEAT_FLOOR, self.cooling_eff - OVERHEAT_SPEED)
        elif self.fault == "oil_cooler_block":
            self.cooler_block = min(1.0, self.cooler_block + COOLER_BLOCK_SPEED)