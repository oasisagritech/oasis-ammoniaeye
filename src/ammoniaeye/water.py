"""Salinity, oxygen and alarm helpers for brackish and freshwater fish ponds.

Everything here is a calculation or a decision rule. Nothing has been checked against a real pond.
Limits marked "owner design value" are starting points to be set for your species and pond.

Sources for the published numbers:
- Practical salinity from conductivity: PSS-78 (UNESCO 1981), valid 2 to 42.
- Oxygen solubility: Garcia and Gordon (1992), Benson and Krause fit, in mg/L.
- Night oxygen forecast and the 4 mg/L-before-dawn rule: Francis-Floyd, "Dissolved Oxygen for
  Fish Production", UF/IFAS FA27. That fact sheet also gives: 5 mg/L or more for good health,
  stress at 2 to 4 mg/L, deaths usually below 2 mg/L.
- Nile tilapia lethal temperatures 11-12 C and 42 C: FAO Cultured Aquatic Species fact sheet.
- Tilapia un-ionized ammonia: no effect at 0.068 mg NH3-N/L, growth reduced from 0.144
  (El-Shafai et al. 2004, Aquaculture 232:117-127, duckweed-fed tilapia).
- Juvenile Nile tilapia grow best at 0-5 ppt (Vitukawalu et al. 2025, JICAD 23:2-9).
- Chloride at least 10 times nitrite: Durborow, Crosby and Brunson, SRAC 462 (catfish).
"""

import math

# ---------------------------------------------------------------- salinity from conductivity

_A = (0.0080, -0.1692, 25.3851, 14.0941, -7.0261, 2.7081)
_B = (0.0005, -0.0056, -0.0066, -0.0375, 0.0636, -0.0144)
_K = 0.0162
_C35_15_US_CM = 42914.0   # conductivity of standard seawater, S = 35, 15 C, in uS/cm


def _finite(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def _require(value, name):
    if not _finite(value):
        raise ValueError(f"{name} is missing or not a finite number: {value!r}")


def _rt(t):
    return (0.6766097 + 2.00564e-2 * t + 1.104259e-4 * t ** 2
            - 6.9698e-7 * t ** 3 + 1.0031e-9 * t ** 4)


def salinity_from_ec(ec_us_cm, temp_c=25.0):
    """Practical salinity (about ppt) from conductivity in uS/cm measured at temp_c (PSS-78).

    If your meter already reports conductivity corrected to 25 C (Atlas EZO-EC does once it is
    given the temperature), pass temp_c=25. PSS-78 is defined for salinity 2 to 42; below 2 the
    result is returned but is approximate, which does not matter for the corrections here.
    """
    _require(ec_us_cm, "conductivity")
    _require(temp_c, "temperature")
    if ec_us_cm < 0:
        raise ValueError("conductivity cannot be negative")
    if not 0 <= temp_c <= 40:
        raise ValueError("temperature outside 0-40 C")
    r = ec_us_cm / (_C35_15_US_CM * _rt(temp_c))
    sr = math.sqrt(r)
    s = sum(a * sr ** i for i, a in enumerate(_A))
    dt = temp_c - 15.0
    s += dt / (1 + _K * dt) * sum(b * sr ** i for i, b in enumerate(_B))
    return max(s, 0.0)


# ---------------------------------------------------------------- oxygen

def do_saturation(temp_c, salinity_ppt=0.0):
    """Oxygen in mg/L of water in equilibrium with air at sea level (Garcia and Gordon 1992)."""
    _require(temp_c, "temperature")
    _require(salinity_ppt, "salinity")
    if not 0 <= temp_c <= 40:
        raise ValueError("temperature outside 0-40 C")
    if not 0 <= salinity_ppt <= 42:
        raise ValueError("salinity outside 0-42 ppt")
    ts = math.log((298.15 - temp_c) / (273.15 + temp_c))
    a = (2.00907, 3.22014, 4.0501, 4.94457, -0.256847, 3.88767)
    b = (-6.24523e-3, -7.37614e-3, -1.0341e-2, -8.17083e-3)
    ln_c = sum(ai * ts ** i for i, ai in enumerate(a))
    ln_c += salinity_ppt * sum(bi * ts ** i for i, bi in enumerate(b)) - 4.88682e-7 * salinity_ppt ** 2
    return math.exp(ln_c) * 1.42905   # mL/L to mg/L


def correct_do_for_salinity(do_fresh_mg_l, temp_c, salinity_ppt):
    """Correct an oxygen reading that was converted to mg/L as if the water were fresh.

    A galvanic or optical probe senses oxygen pressure. If it converts to mg/L assuming fresh
    water, it reads high in brackish water (about 5% at 10 ppt and 11% at 20 ppt, 28 C).
    Use this ONLY for such a probe. Do not use it if the probe or circuit already applies
    salinity (for Atlas EZO-DO send the salinity with its S command instead).
    """
    _require(do_fresh_mg_l, "dissolved oxygen")
    if do_fresh_mg_l < 0:
        raise ValueError("dissolved oxygen cannot be negative")
    return do_fresh_mg_l * do_saturation(temp_c, salinity_ppt) / do_saturation(temp_c, 0.0)


def project_do(times_h, do_mg_l, at_h):
    """Straight-line projection of evening oxygen readings to a later time (FA27 method).

    times_h: hours of each reading on one clock (for example 19.0, 20.0, 21.5);
    at_h: the hour to project to (for example 30.5 for 06:30 the next morning when the evening
    readings are counted from midnight). Needs at least two readings at least 1 hour apart, all
    taken after dusk (oxygen still rises before dusk, which would make the line wrong). Returns
    the projected mg/L, never below zero.
    """
    pts = list(zip(times_h, do_mg_l))
    if len(pts) < 2:
        raise ValueError("need at least two evening readings")
    for t, v in pts:
        _require(t, "reading time")
        _require(v, "dissolved oxygen")
    ts = [t for t, _ in pts]
    if max(ts) - min(ts) < 1.0:
        raise ValueError("evening readings must span at least 1 hour")
    _require(at_h, "forecast time")
    if at_h <= max(ts):
        raise ValueError("forecast time must be after the last reading")
    n = len(pts)
    mt = sum(ts) / n
    mv = sum(v for _, v in pts) / n
    slope = sum((t - mt) * (v - mv) for t, v in pts) / sum((t - mt) ** 2 for t in ts)
    return max(mv + slope * (at_h - mt), 0.0)


# ---------------------------------------------------------------- species profiles

PROFILES = {
    "tilapia": {
        "do_alarm_mg_l": 3.0,          # siren now; FA27: stress 2-4, deaths below 2 (owner design value)
        "do_forecast_alarm_mg_l": 4.0,  # FA27: emergency aeration if projected below 4 before dawn
        "do_low_mg_l": 4.0,            # aerate prompt (owner design value, unchanged)
        "do_ok_mg_l": 5.5,             # may reduce aeration (owner design value, unchanged)
        "nh3_look_mg_l": 0.02,         # NH3-N, look closer (owner design value, unchanged)
        "nh3_act_mg_l": 0.068,         # NH3-N, El-Shafai et al. 2004 no-effect level
        "salinity_max_ppt": 5.0,       # best growth 0-5 ppt (Vitukawalu et al. 2025)
        "temp_cold_alarm_c": 13.0,     # lethal 11-12 C (FAO); alarm margin is an owner design value
        "temp_hot_alarm_c": 40.0,      # lethal 42 C (FAO); alarm margin is an owner design value
    },
    "mullet": {
        # No mullet-specific oxygen, ammonia or temperature limits were found; the general FA27
        # oxygen values and the tilapia ammonia values are used as owner design values.
        "do_alarm_mg_l": 3.0,
        "do_forecast_alarm_mg_l": 4.0,
        "do_low_mg_l": 4.0,
        "do_ok_mg_l": 5.5,
        "nh3_look_mg_l": 0.02,
        "nh3_act_mg_l": 0.068,
        "salinity_max_ppt": None,      # adults tolerate 0-75 ppt (FAO); juveniles below 4-7 cm do not
        "temp_cold_alarm_c": None,
        "temp_hot_alarm_c": None,
    },
}
# Tilapia with mullet: tilapia is the more sensitive species on salinity and temperature.
PROFILES["tilapia_mullet"] = dict(PROFILES["tilapia"])

CHLORIDE_NITRITE_MIN_RATIO = 10.0


def profile(name):
    try:
        return PROFILES[name]
    except KeyError:
        raise ValueError("unknown profile %r; choose from %s" % (name, ", ".join(sorted(PROFILES))))


# ---------------------------------------------------------------- alarms

def alarms(do_mg_l, temp_c, projected_dawn_do_mg_l=None, profile_name="tilapia", seconds_since_reading=None,
           max_reading_age_s=1800):
    """Return alarm codes that should sound the siren (and send an SMS where there is signal).

    Unlike advice(), these are for things that can kill fish within hours. Codes:
      SENSOR       oxygen or temperature reading missing, impossible, or older than max_reading_age_s
      DO_LOW       oxygen below the profile's alarm level now
      DO_FORECAST  the evening trend projects oxygen below the forecast level before dawn
      COLD / HOT   water temperature near the species' lethal limits
    A bad reading raises SENSOR and is left out of the other checks; it never silences them.
    """
    p = profile(profile_name)
    out = []
    do_ok = _finite(do_mg_l) and do_mg_l >= 0
    t_ok = _finite(temp_c) and 0 <= temp_c <= 45
    stale = seconds_since_reading is not None and (not _finite(seconds_since_reading)
                                                   or seconds_since_reading > max_reading_age_s)
    if not do_ok or not t_ok or stale:
        out.append("SENSOR")
    if do_ok and not stale and do_mg_l < p["do_alarm_mg_l"]:
        out.append("DO_LOW")
    if (projected_dawn_do_mg_l is not None and _finite(projected_dawn_do_mg_l)
            and projected_dawn_do_mg_l < p["do_forecast_alarm_mg_l"] and "DO_LOW" not in out):
        out.append("DO_FORECAST")
    if t_ok and not stale:
        if p["temp_cold_alarm_c"] is not None and temp_c < p["temp_cold_alarm_c"]:
            out.append("COLD")
        if p["temp_hot_alarm_c"] is not None and temp_c > p["temp_hot_alarm_c"]:
            out.append("HOT")
    return out


ALARM_TEXT = {
    "SENSOR": "Pond pod: oxygen or temperature reading missing or old. Check the probe and power.",
    "DO_LOW": "Pond pod: oxygen is low now. Start aeration and stop feeding.",
    "DO_FORECAST": "Pond pod: oxygen is falling fast tonight and may drop below 4 mg/L before dawn. Prepare aeration.",
    "COLD": "Pond pod: water is close to the cold limit for tilapia.",
    "HOT": "Pond pod: water is close to the hot limit for tilapia.",
}


def nitrite_check(nitrite_n_mg_l, chloride_mg_l):
    """True when chloride is at least 10 times nitrite (SRAC 462). Record the nitrite kit's basis."""
    _require(nitrite_n_mg_l, "nitrite")
    _require(chloride_mg_l, "chloride")
    if nitrite_n_mg_l < 0 or chloride_mg_l < 0:
        raise ValueError("nitrite and chloride cannot be negative")
    if nitrite_n_mg_l == 0:
        return True
    return chloride_mg_l / nitrite_n_mg_l >= CHLORIDE_NITRITE_MIN_RATIO
