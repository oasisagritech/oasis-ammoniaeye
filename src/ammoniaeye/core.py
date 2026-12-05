"""Pond water calculations. Decision limits are owner design values, not validated limits.

Unionized ammonia uses the freshwater equations of Emerson et al. (1975):
  pKa = 0.09018 + 2729.92 / (T + 273.15)
  fraction NH3 = 1 / (1 + 10 ** (pKa - pH))
It ignores salinity, so it is NOT suitable for brackish or sea water without a correction.
"""

DO_LOW_MG_L = 4.0        # aerate now below this (owner design value)
DO_OK_MG_L = 5.5         # may reduce aeration above this (owner design value)
NH3_LIMIT_MG_L = 0.02    # reduce or skip feeding above this (owner design value)
PH_SWING_LIMIT = 0.5     # check buffering above this day swing (owner design value)


def unionized_fraction(ph, temp_c):
    if not 0 <= ph <= 14:
        raise ValueError("pH must be between 0 and 14")
    if not 0 <= temp_c <= 45:
        raise ValueError("temperature outside 0-45 C")
    pka = 0.09018 + 2729.92 / (temp_c + 273.15)
    return 1.0 / (1.0 + 10 ** (pka - ph))


def unionized_nh3(tan_mg_l, ph, temp_c):
    """Toxic NH3-N in mg/L from total ammonia nitrogen, pH and temperature."""
    if tan_mg_l < 0:
        raise ValueError("TAN cannot be negative")
    return tan_mg_l * unionized_fraction(ph, temp_c)


def advice(do_mg_l, nh3_mg_l, ph_swing):
    """Return a list of plain prompts. They are prompts to look, not commands."""
    out = []
    if do_mg_l < DO_LOW_MG_L:
        out.append("Dissolved oxygen low: consider aerating now.")
    elif do_mg_l > DO_OK_MG_L:
        out.append("Dissolved oxygen comfortable: aeration could be reduced.")
    if nh3_mg_l > NH3_LIMIT_MG_L or do_mg_l < DO_LOW_MG_L:
        out.append("Consider reducing or skipping the next feeding.")
    if nh3_mg_l > NH3_LIMIT_MG_L:
        out.append("Consider exchanging water or routing pond water to duckweed or crops.")
    if ph_swing > PH_SWING_LIMIT:
        out.append("pH swings widely between morning and afternoon: check water buffering.")
    return out
