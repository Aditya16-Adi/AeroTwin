# AeroTwin

A simulation-based digital twin **prototype** of a Rotax 912 ULS-class four-stroke aircraft piston engine.
The simulator produces synthetic sensor data (RPM, CHT, oil temperature, oil pressure, fuel flow) once per second,
with noise and injectable faults. Later stages add rule-based fault detection, a Django API and a web dashboard.

> Status: simulator working. Fault detection, backend and dashboard are planned.

## Honest limitations

- The model is a **simplified reduced-order model** based on published limits, not real combustion physics.
- All sensor data is **synthetic** and has **not been validated** against a real engine.
- Only the operating limits and three fuel-consumption points come from Rotax / aviation authority documents.
  All response rates, temperature levels, oil pressure constants, noise levels and fault speeds are tuning values.
- Fault detection results on this data show that the pipeline works, not that detection works on real engines.

## Reference engine

Rotax 912 ULS (about 100 hp). Verify every value in `limits.py` against the Rotax OM-912 manual edition you cite.

## Project structure

```
aerotwin/
├── limits.py      # verified limits and fuel points
├── engine.py      # EngineSim: equations and sensor noise
├── faults.py      # fault names, speeds and hidden health variables
├── scenarios.py   # throttle vs time and fault timing
├── run_sim.py     # runs the simulation and saves a CSV
├── plot.py        # plots a CSV with limit lines
└── data/          # generated CSV files (not committed)
```

## How to run

```
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
mkdir data                      # first time only

python run_sim.py               # normal flight
python run_sim.py oil_leak      # or overheat, oil_cooler_block
python plot.py                  # plots data/engine_data_normal.csv
python plot.py data/engine_data_oil_leak.csv
```

## Data format (CSV columns)

`time, throttle, rpm, cht, oil_temp, oil_press, fuel_flow, fault_label`

`fault_label` is `none` or the name of the active fault.

## Faults

| Fault | Symptom |
|---|---|
| `oil_leak` | Oil pressure falls, oil temperature rises slightly |
| `overheat` | CHT and oil temperature climb past limits |
| `oil_cooler_block` | Oil temperature rises faster than CHT |

## Roadmap

1. Simulator (done)
2. Rule-based fault detection (`detection.py`)
3. Dashboard with simulated data
4. Django API
5. Live streaming and ML-based anomaly detection
