"""Virtual check of the dusk-to-dawn oxygen forecast (water.project_do + water.alarms).

    python sim/dawn_forecast.py             # 200 simulated ponds x 14 nights

Uses the same simulated tilapia ponds as pond_mc.py. Each night the pod takes its readings from
19:00 to 22:00, projects them in a straight line to 06:00 (the FA27 method), and raises
DO_FORECAST if the projection is below 4 mg/L. The result is compared with the true lowest oxygen
between 22:00 and 07:00. Pond behaviour is assumed (see sim/README.md); nothing here is measured.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
from pond_mc import DAYS, STEP_MIN, STEPS_PER_DAY, pond  # noqa: E402
from ammoniaeye import water  # noqa: E402

LIMIT = water.PROFILES["tilapia"]["do_forecast_alarm_mg_l"]


def nights(runs, seed, do_sd=0.2, evening=(19.0, 22.0), dawn=30.0):
    rng = np.random.default_rng(seed)
    noise = np.random.default_rng(seed + 7)
    counts = {"nights": 0, "true_low": 0, "warned": 0, "hit": 0, "missed": 0, "false": 0}
    for _ in range(runs):
        hour, day, do, ph, temp, tan = pond(rng)
        t_abs = np.arange(len(do)) * STEP_MIN / 60.0
        for d in range(DAYS - 1):
            start = d * 24
            ev = (t_abs >= start + evening[0]) & (t_abs <= start + evening[1])
            night = (t_abs > start + evening[1]) & (t_abs <= start + 31.0)
            meas = do[ev] + noise.normal(0, do_sd, ev.sum())
            proj = water.project_do(t_abs[ev] - start, meas, dawn)
            warned = "DO_FORECAST" in water.alarms(float(meas[-1]), 28.0, proj)
            true_low = do[night].min() < LIMIT
            true_low, warned = bool(true_low), bool(warned)
            counts["nights"] += 1
            counts["true_low"] += int(true_low)
            counts["warned"] += int(warned)
            counts["hit"] += int(warned and true_low)
            counts["missed"] += int(true_low and not warned)
            counts["false"] += int(warned and not true_low)
    c = counts
    return {
        **c,
        "missed_share_of_true_low": c["missed"] / c["true_low"] if c["true_low"] else 0.0,
        "false_share_of_warned": c["false"] / c["warned"] if c["warned"] else 0.0,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--seed", type=int, default=20261220)
    ap.add_argument("--output", type=Path, default=HERE / "results" / "dawn_forecast.json")
    a = ap.parse_args(argv)
    report = {"note": "Predicted from assumed pond behaviour; not measured.", "runs": a.runs, "seed": a.seed,
              "settings": {}}
    for name, kw in {"readings 19:00-22:00": {}, "readings 19:00-21:00": {"evening": (19.0, 21.0)},
                     "readings 19:00-22:00, noisy probe (0.4 mg/L)": {"do_sd": 0.4}}.items():
        r = nights(a.runs, a.seed, **kw)
        report["settings"][name] = r
        print(f"{name}: nights below {LIMIT} mg/L {r['true_low']}/{r['nights']}, "
              f"missed {r['missed_share_of_true_low']:.1%}, false when warned {r['false_share_of_warned']:.1%}")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    main()
