"""EngineSim: simplified reduced-order model of a Rotax 912 ULS-class engine.

Update order each second (dt = 1 s):
    throttle -> rpm -> heat (CHT) -> oil temp -> oil pressure -> fuel flow
The internal state is the TRUE value. Noise is added only in _read_sensors().

Every sensor uses a first-order response:
    value += (target - value) * rate
A small rate means a slow sensor (large time constant, about 1/rate seconds).
"""
import numpy as np
from limits import LIMITS, FUEL_CURVE_RPM, FUEL_CURVE_LPH
from faults import FaultState

# ---- TUNING VALUES (chosen to look plausible, NOT from the manual) ----
RATE_RPM = 0.15          # fast: tau about 7 s
RATE_CHT = 0.02          # slow: tau about 50 s
RATE_OIL_TEMP = 0.01     # slower: tau about 100 s
RATE_OIL_PRESS = 0.30    # fast

CHT_BASE = 85.0          # deg C at zero power (before idle heat)
CHT_IDLE_RISE = 3.0      # extra deg C at idle  -> about 88 C at idle
CHT_FULL_RISE = 37.0     # extra deg C at max continuous -> about 125 C
OIL_TEMP_BELOW_CHT = 15.0

OIL_PRESS_BASE = 1.2     # bar
OIL_PRESS_PER_RPM = 3.0  # bar added at max continuous rpm
OIL_PRESS_HOT_DROP = 0.02  # bar lost per deg C of oil above 90 C

NOISE = {                # standard deviation of sensor noise
    "rpm": 15.0,
    "cht": 0.5,
    "oil_temp": 0.4,
    "oil_press": 0.03,
    "fuel_flow": 0.15,
}


class EngineSim:
    def __init__(self, seed=None):
        self.rng = np.random.default_rng(seed)

        # true internal state (no noise)
        self.rpm = float(LIMITS["rpm_idle"])
        self.cht = 85.0
        self.oil_temp = 70.0
        self.oil_press = 2.0
        self.fuel_flow = 3.0

        # fault state lives in faults.py
        self.faults = FaultState()

    # ---------- public API ----------
    @property
    def fault(self):
        """Name of the active fault, or None."""
        return self.faults.fault

    def set_fault(self, name):
        self.faults.set(name)

    def step(self, throttle):
        """Advance the engine by one second. throttle is 0-100 (%)."""
        throttle = min(max(throttle, 0.0), 100.0)
        self._update_faults()
        self._update_rpm(throttle)
        self._update_temps()
        self._update_oil_pressure()
        self._update_fuel_flow()
        return self._read_sensors()

    # ---------- internal updates ----------
    def _power_fraction(self):
        """0 at idle, 1 at max continuous rpm."""
        idle = LIMITS["rpm_idle"]
        full = LIMITS["rpm_max_cont"]
        return min(max((self.rpm - idle) / (full - idle), 0.0), 1.2)

    def _update_faults(self):
        self.faults.update()

    def _update_rpm(self, throttle):
        idle = LIMITS["rpm_idle"]
        full = LIMITS["rpm_max_cont"]          # 100% throttle = max continuous
        target = idle + throttle * (full - idle) / 100.0   # slope = 41 rpm per %
        self.rpm += (target - self.rpm) * RATE_RPM

    def _update_temps(self):
        p = self._power_fraction()
        heat_rise = CHT_IDLE_RISE + CHT_FULL_RISE * p
        cht_target = CHT_BASE + heat_rise / self.faults.cooling_eff
        self.cht += (cht_target - self.cht) * RATE_CHT

        oil_target = self.cht - OIL_TEMP_BELOW_CHT
        oil_target += 40.0 * self.faults.cooler_block        # blocked cooler
        oil_target += 15.0 * (1.0 - self.faults.leak_factor)  # less oil = hotter
        self.oil_temp += (oil_target - self.oil_temp) * RATE_OIL_TEMP

    def _update_oil_pressure(self):
        rpm_part = OIL_PRESS_PER_RPM * (self.rpm / LIMITS["rpm_max_cont"])
        target = OIL_PRESS_BASE + rpm_part
        hot = max(0.0, self.oil_temp - 90.0)
        target -= OIL_PRESS_HOT_DROP * hot
        target *= self.faults.leak_factor                     # oil leak fault
        self.oil_press += (target - self.oil_press) * RATE_OIL_PRESS

    def _update_fuel_flow(self):
        self.fuel_flow = float(np.interp(self.rpm, FUEL_CURVE_RPM, FUEL_CURVE_LPH))

    def _read_sensors(self):
        """What the sensors report: true value + noise."""
        n = self.rng.normal
        return {
            "rpm": self.rpm + n(0, NOISE["rpm"]),
            "cht": self.cht + n(0, NOISE["cht"]),
            "oil_temp": self.oil_temp + n(0, NOISE["oil_temp"]),
            "oil_press": max(0.0, self.oil_press + n(0, NOISE["oil_press"])),
            "fuel_flow": max(0.0, self.fuel_flow + n(0, NOISE["fuel_flow"])),
        }


if __name__ == "__main__":
    # Quick Stage-1 style test: idle for 20 s, then full throttle
    sim = EngineSim(seed=1)
    for t in range(100):
        throttle = 0 if t < 20 else 100
        r = sim.step(throttle)
        if t % 10 == 0:
            print(t, round(r["rpm"]), round(r["cht"], 1),
                  round(r["oil_temp"], 1), round(r["oil_press"], 2))