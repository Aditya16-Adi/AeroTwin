"""Run the simulation and save a CSV.

Usage:
    python run_sim.py                  -> normal flight
    python run_sim.py oil_leak         -> oil leak starting at t = 600 s
    python run_sim.py overheat
    python run_sim.py oil_cooler_block
"""
import sys
import pandas as pd
from engine import EngineSim
from scenarios import get_throttle, get_fault, FLIGHT_SECONDS


def main():
    fault_name = sys.argv[1] if len(sys.argv) > 1 else None
    sim = EngineSim(seed=42)
    rows = []

    for t in range(FLIGHT_SECONDS):
        throttle = get_throttle(t)
        sim.set_fault(get_fault(t, fault_name))
        reading = sim.step(throttle)

        reading["time"] = t
        reading["throttle"] = throttle
        reading["fault_label"] = sim.fault or "none"
        rows.append(reading)

    df = pd.DataFrame(rows)[["time", "throttle", "rpm", "cht", "oil_temp",
                             "oil_press", "fuel_flow", "fault_label"]]
    out = f"data/engine_data_{fault_name or 'normal'}.csv"
    df.to_csv(out, index=False)
    print("Saved", len(df), "rows to", out)


if __name__ == "__main__":
    main()