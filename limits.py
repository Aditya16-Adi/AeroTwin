"""Rotax 912 ULS reference limits (see AeroTwin Engine Reference document).
Verify every value against the Rotax OM-912 manual edition you cite."""

LIMITS = {
    # Speed
    "rpm_idle": 1400,
    "rpm_max_cont": 5500,
    "rpm_max": 5800,          # take-off, max 5 minutes

    # Temperatures (°C)
    "cht_max": 135,
    "coolant_max": 120,
    "oil_temp_min": 50,
    "oil_temp_max": 130,
    "oil_temp_normal_low": 90,
    "oil_temp_normal_high": 110,

    # Oil pressure (bar)
    "oil_press_min": 0.8,     # below 3500 rpm
    "oil_press_normal_low": 2.0,
    "oil_press_normal_high": 5.0,
    "oil_press_max": 7.0,     # cold start only

    # Fuel pressure (bar)
    "fuel_press_min": 0.15,
    "fuel_press_max": 0.4,
}

# Fuel consumption (L/h) at known power settings, 912 ULS (verified):
#   75% continuous ~5000 rpm -> 18.5
#   max continuous  5500 rpm -> 25.0
#   take-off        5800 rpm -> 27.0
# Idle value (3.0) is a TUNING value, not from the manual.
FUEL_CURVE_RPM = [1400, 5000, 5500, 5800]
FUEL_CURVE_LPH = [3.0, 18.5, 25.0, 27.0]