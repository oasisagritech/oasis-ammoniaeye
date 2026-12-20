"""Virtual build of AmmoniaEye: a simulated tilapia pond read by modelled sensors, run through the
kit's own calculation and prompts (src/ammoniaeye/core.py).

    python sim/pond_mc.py                # 200 simulated 14-day deployments per sensor setting
    python sim/pond_mc.py --runs 1000

For every 10-minute step it compares the prompts the pod would show from its sensor readings with
the prompts the true water would give, and counts false alarms and missed alarms per prompt.
Pond behaviour and sensor errors are assumptions (see sim/README.md); nothing here is measured.
"""
import argparse
import json
import sys
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from ammoniaeye import core  # noqa: E402

STEP_MIN, DAYS = 10, 14
STEPS_PER_DAY = 24 * 60 // STEP_MIN
PROMPTS = {
    "aerate": "Dissolved oxygen low",
    "reduce aeration": "Dissolved oxygen comfortable",
    "skip feeding": "reducing or skipping",
    "exchange water": "exchanging water",
    "check buffering": "pH swings",
}


@dataclass(frozen=True)
class Sensors:
    do_sd: float = 0.2            # galvanic DO probe after calibration, mg/L
    do_drift_per_day: float = 0.0 # fouling: fraction of reading lost per day (galvanic probes read low)
    ph_offset_u: float = 0.1      # gel electrode after 2-point calibration (uniform ±), pH units
    ph_drift_per_day: float = 0.0
    temp_offset_u: float = 0.5    # DS18B20 datasheet bound, °C
    tan_steps: tuple = ()         # colour levels the camera can tell apart; empty = continuous
    tan_rel_sd: float = 0.15      # camera read of the test cup between levels, fraction of reading
    tan_reads_per_day: int = 1    # photograph once a day, 1-2 h after the main feeding
    tan_read_hour: int = 11       # the original 11:00 read; wiring.md now uses 16:00 (see README)
    tan_hold_hours: float = 24.0  # how long the pod keeps using a cup reading before it lapses


SETTINGS = {
    "perfect sensors, cup read once a day": Sensors(do_sd=0, ph_offset_u=0, temp_offset_u=0, tan_rel_sd=0),
    "fresh calibration, continuous colour read": Sensors(),
    "colour chart steps 0/0.25/0.5/1/2/4 mg/L": Sensors(tan_steps=(0, 0.25, 0.5, 1, 2, 4)),
    "two weeks of fouling, no recalibration": Sensors(do_drift_per_day=0.01, ph_drift_per_day=0.02),
    "twice-daily cup reads": Sensors(tan_reads_per_day=2),
    "perfect sensors, cup reading lapses after 3 h": Sensors(do_sd=0, ph_offset_u=0, temp_offset_u=0,
                                                              tan_rel_sd=0, tan_hold_hours=3),
    "fresh calibration, cup reading lapses after 3 h": Sensors(tan_hold_hours=3),
    "fresh calibration, cup read at 16:00 (afternoon pH peak)": Sensors(tan_read_hour=16),
}


def pond(rng):
    """True DO, pH, temperature and total ammonia for one 14-day deployment (intensive tilapia pond)."""
    n = DAYS * STEPS_PER_DAY
    hour = (np.arange(n) * STEP_MIN / 60.0) % 24
    day = np.arange(n) // STEPS_PER_DAY
    sun = np.clip(np.sin((hour - 6) / 12 * np.pi), 0, None)  # daylight 06:00-18:00
    cloud = rng.uniform(0.5, 1.0, DAYS)[day]                  # cloudy days photosynthesise less
    # Ponds differ: night-time oxygen floor, bloom strength and buffering are drawn per pond so that
    # every prompt is sometimes near its limit. Oxygen falls through the night, peaks mid-afternoon.
    floor, amp = rng.uniform(2.5, 6.0), rng.uniform(2.0, 6.0)
    night = np.clip(np.cos((hour - 0) / 24 * 2 * np.pi) * 0.5 + 0.5, 0, 1)  # sag deepest before dawn
    light = np.convolve(sun, np.ones(18) / 18, "same")
    do = floor + 1.0 * (1 - night) + amp * cloud * light + rng.normal(0, 0.15, n)
    do = np.clip(do, 0.5, 14)
    # pH follows CO2 uptake: high in the afternoon; poorly buffered ponds swing more.
    ph_base, ph_amp = rng.uniform(7.0, 7.9), rng.uniform(0.2, 1.1)
    ph = ph_base + ph_amp * cloud * np.convolve(sun, np.ones(12) / 12, "same") + rng.normal(0, 0.03, n)
    temp = 28.5 + 2.0 * np.sin((hour - 9) / 24 * 2 * np.pi) + rng.normal(0, 0.1, n)
    # Total ammonia: slow build-up with a peak 2-4 h after the 08:00 and 15:00 feedings.
    base = rng.uniform(0.1, 0.6) * (1 + 0.5 * np.sin(day / DAYS * np.pi))
    pulse = sum(np.exp(-0.5 * (((hour - h - 3) % 24) / 1.5) ** 2) for h in (8, 15))
    tan = np.clip(base + 0.25 * pulse * rng.uniform(0.5, 1.5) + rng.normal(0, 0.02, n), 0, None)
    return hour, day, do, ph, temp, tan


def prompts(do, nh3, swing):
    msgs = core.advice(do, nh3, swing)
    return {name: any(key in m for m in msgs) for name, key in PROMPTS.items()}


def read(rng, s: Sensors, hour, day, do, ph, temp, tan):
    n = len(do)
    d = day.astype(float)
    do_m = do * (1 - s.do_drift_per_day * d) + rng.normal(0, s.do_sd, n)
    ph_m = ph + rng.uniform(-s.ph_offset_u, s.ph_offset_u) + s.ph_drift_per_day * d * rng.choice([-1, 1])
    temp_m = temp + rng.uniform(-s.temp_offset_u, s.temp_offset_u)
    # The cup is photographed at fixed times; the pod uses the latest reading until the next one.
    read_hours = (s.tan_read_hour,) if s.tan_reads_per_day == 1 else (s.tan_read_hour, 18)
    tan_m = np.empty(n)
    held, age = None, 0.0
    for i in range(n):
        age += STEP_MIN / 60
        if held is None or (hour[i] in read_hours):
            age = 0.0
            value = tan[i] * (1 + rng.normal(0, s.tan_rel_sd))
            if s.tan_steps:
                steps = np.array(s.tan_steps)
                value = steps[np.argmin(np.abs(steps - value))]
            held = max(value, 0.0)
        tan_m[i] = held if age <= s.tan_hold_hours else 0.0  # lapsed: no ammonia prompt
    return do_m, np.clip(ph_m, 0, 14), np.clip(temp_m, 0, 45), tan_m


def daily_swing(ph, day):
    swing = np.empty_like(ph)
    for d in np.unique(day):
        idx = day == d
        swing[idx] = ph[idx].max() - ph[idx].min()
    return swing


def evaluate(s: Sensors, runs: int, seed: int) -> dict:
    pond_rng = np.random.default_rng(seed)       # the same ponds for every sensor setting
    rng = np.random.default_rng(seed + 1)
    counts = {p: {"true": 0, "shown": 0, "false_alarm": 0, "missed": 0} for p in PROMPTS}
    steps = 0
    for _ in range(runs):
        hour, day, do, ph, temp, tan = pond(pond_rng)
        do_m, ph_m, temp_m, tan_m = read(rng, s, hour, day, do, ph, temp, tan)
        swing, swing_m = daily_swing(ph, day), daily_swing(ph_m, day)
        for i in range(len(do)):
            truth = prompts(do[i], core.unionized_nh3(tan[i], ph[i], temp[i]), swing[i])
            shown = prompts(do_m[i], core.unionized_nh3(tan_m[i], ph_m[i], temp_m[i]), swing_m[i])
            for p in PROMPTS:
                c = counts[p]
                c["true"] += truth[p]
                c["shown"] += shown[p]
                c["false_alarm"] += shown[p] and not truth[p]
                c["missed"] += truth[p] and not shown[p]
        steps += len(do)
    out = {}
    for p, c in counts.items():
        out[p] = {
            "true_share_of_time": c["true"] / steps,
            "missed_share_of_true": c["missed"] / c["true"] if c["true"] else 0.0,
            "false_share_of_shown": c["false_alarm"] / c["shown"] if c["shown"] else 0.0,
        }
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", type=int, default=200)
    parser.add_argument("--seed", type=int, default=20261208)
    parser.add_argument("--output", type=Path, default=HERE / "results" / "pond_mc.json")
    args = parser.parse_args(argv)
    report = {"note": "Predicted from assumed pond behaviour and sensor errors; not measured.",
              "runs": args.runs, "seed": args.seed, "settings": {}}
    for name, s in SETTINGS.items():
        r = evaluate(s, args.runs, args.seed)
        report["settings"][name] = {"sensors": asdict(s), "prompts": r}
        print(f"\n{name}")
        print(f"  {'prompt':16s} {'true, % of time':>16s} {'missed':>8s} {'false when shown':>17s}")
        for p, v in r.items():
            print(f"  {p:16s} {v['true_share_of_time']:16.1%} {v['missed_share_of_true']:8.1%} "
                  f"{v['false_share_of_shown']:17.1%}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nwrote {args.output}")
    return report


if __name__ == "__main__":
    main()
