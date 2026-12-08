"""Pond water calculations. Decision limits are owner design values, not validated limits.

Unionized ammonia uses the freshwater equations of Emerson et al. (1975):
  pKa = 0.09018 + 2729.92 / (T + 273.15)
  fraction NH3 = 1 / (1 + 10 ** (pKa - pH))
It ignores salinity, so it is NOT suitable for brackish or sea water without a correction.

Units: every ammonia value in this module is mg/L of NITROGEN. The input is total ammonia
nitrogen (TAN, mg/L NH3-N + NH4-N) and the result is un-ionized ammonia nitrogen (mg/L NH3-N).
Test kits report either "as N" or as NH3 or NH4; convert with tan_as_n() before calling
unionized_nh3(). Literature limits are often quoted as mg/L NH3; nh3_n_to_nh3() converts.
Mixing the two bases is an error of about 22% (NH3) or 29% (NH4).
The conversion is only for kits that measure TOTAL ammonia. A kit or probe that already
reports free (un-ionized) ammonia must not be passed to unionized_nh3(): that would apply
the pH and temperature fraction twice.

Missing or impossible readings (NaN, infinity, negative) never pass silently: the
calculations raise ValueError, and advice() names the bad reading instead of staying quiet.
The ammonia test is far rarer than the probes, so advice() also flags an old test.
"""

import math

N_G_MOL, NH3_G_MOL, NH4_G_MOL = 14.007, 17.031, 18.039
NH3_PER_N = NH3_G_MOL / N_G_MOL   # 1.216
NH4_PER_N = NH4_G_MOL / N_G_MOL   # 1.288

DO_LOW_MG_L = 4.0        # aerate now below this (owner design value)
DO_OK_MG_L = 5.5         # may reduce aeration above this (owner design value)
NH3_LIMIT_MG_L = 0.02    # mg/L NH3-N; reduce or skip feeding above this (owner design value)
PH_SWING_LIMIT = 0.5     # check buffering above this day swing (owner design value)
NH3_STALE_H = 24.0       # an ammonia test older than this is flagged as stale (owner design value)


def _finite(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def _require(value, name):
    if not _finite(value):
        raise ValueError(f"{name} is missing or not a finite number: {value!r}")


def unionized_fraction(ph, temp_c):
    _require(ph, "pH")
    _require(temp_c, "temperature")
    if not 0 <= ph <= 14:
        raise ValueError("pH must be between 0 and 14")
    if not 0 <= temp_c <= 45:
        raise ValueError("temperature outside 0-45 C")
    pka = 0.09018 + 2729.92 / (temp_c + 273.15)
    return 1.0 / (1.0 + 10 ** (pka - ph))


def tan_as_n(value_mg_l, reported_as):
    """Total ammonia from a test kit, converted to mg/L nitrogen (TAN-N).

    Only for kits that measure TOTAL ammonia (NH3 + NH4+); never for a free-ammonia reading.
    reported_as: "N" if the kit says "as N" / "NH3-N" / "TAN-N"; "NH3" if it reports
    mg/L ammonia (NH3); "NH4" if it reports mg/L ammonium (NH4+). Read the kit's label.
    """
    factor = {"N": 1.0, "NH3": NH3_PER_N, "NH4": NH4_PER_N}.get(reported_as)
    if factor is None:
        raise ValueError('reported_as must be "N", "NH3" or "NH4"')
    _require(value_mg_l, "ammonia reading")
    if value_mg_l < 0:
        raise ValueError("ammonia cannot be negative")
    return value_mg_l / factor


def nh3_n_to_nh3(nh3_n_mg_l):
    """Un-ionized ammonia as nitrogen (mg/L NH3-N) to mg/L NH3, the basis of many published limits."""
    return nh3_n_mg_l * NH3_PER_N


def unionized_nh3(tan_mg_l, ph, temp_c):
    """Un-ionized ammonia in mg/L NH3-N from total ammonia nitrogen (mg/L TAN-N), pH and temperature."""
    _require(tan_mg_l, "TAN")
    if tan_mg_l < 0:
        raise ValueError("TAN cannot be negative")
    return tan_mg_l * unionized_fraction(ph, temp_c)


def advice(do_mg_l, nh3_mg_l, ph_swing, nh3_age_h=None, stale_h=NH3_STALE_H):
    """Return a list of plain prompts. They are prompts to look, not commands.

    nh3_mg_l is un-ionized ammonia as N. nh3_age_h is the hours since the ammonia test it came
    from (None if unknown). A missing, non-finite or negative reading gives a "check the
    sensor" prompt and is left out of the other checks; it never silences them.
    """
    out = []
    bad = [name for name, v in (("dissolved oxygen", do_mg_l), ("ammonia", nh3_mg_l), ("pH swing", ph_swing))
           if not _finite(v) or v < 0]
    if bad:
        out.append("Missing or impossible reading (" + ", ".join(bad) + "): check the sensor or test before acting.")
    do_ok, nh3_ok, swing_ok = ("dissolved oxygen" not in bad, "ammonia" not in bad, "pH swing" not in bad)
    do_low = do_ok and do_mg_l < DO_LOW_MG_L
    nh3_high = nh3_ok and nh3_mg_l > NH3_LIMIT_MG_L
    if do_low:
        out.append("Dissolved oxygen low: consider aerating now.")
    elif do_ok and do_mg_l > DO_OK_MG_L:
        out.append("Dissolved oxygen comfortable: aeration could be reduced.")
    if nh3_high or do_low:
        out.append("Consider reducing or skipping the next feeding.")
    if nh3_high:
        out.append("Consider exchanging water or routing pond water to duckweed or crops.")
    if nh3_ok and nh3_age_h is not None and (not _finite(nh3_age_h) or nh3_age_h > stale_h):
        out.append("Ammonia test is stale (older than %g h): test again before relying on it." % stale_h)
    if swing_ok and ph_swing > PH_SWING_LIMIT:
        out.append("pH swings widely between morning and afternoon: check water buffering.")
    return out
