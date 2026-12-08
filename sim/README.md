# AmmoniaEye virtual build

AmmoniaEye has no device code yet, so the virtual build tests the part that exists: the calculation
and prompts in `src/ammoniaeye/core.py`. A simulated intensive tilapia pond (oxygen sagging at night
and peaking in the afternoon, pH rising with photosynthesis, ammonia peaking after the 08:00 and
15:00 feedings) is read every 10 minutes by modelled sensors. Each reading goes through the kit's own
`unionized_nh3` and `advice`, and the prompts are compared with the prompts the true water would
give. Ponds differ in night oxygen, bloom strength and buffering, so every prompt is tested near its
limit.

Nothing here is measured. It shows where the design is weak before parts are bought.

    python -m pytest -q          # includes sim/test_pond_mc.py
    python sim/pond_mc.py        # 200 ponds x 14 days per setting, about a minute

## What it found (2026-12-08)

Share of each prompt's appearances that were wrong ("false when shown") and share of real cases
not prompted ("missed"), 200 simulated 14-day deployments:

| Setting | Aerate: false / missed | Exchange water (NH₃): false / missed |
| --- | --- | --- |
| Perfect sensors, cup read once a day at 11:00 | 0% / 0% | **32% / 0%** |
| Freshly calibrated sensors, cup at 11:00 | 7% / 7% | 33% / 2% |
| Colour chart with steps 0, 0.25, 0.5, 1, 2, 4 mg/L | 7% / 7% | 31% / 6% |
| Two weeks of probe fouling, no recalibration | **22%** / 2% | 37% / 7% |
| Cup read twice a day (11:00 and 18:00) | 7% / 7% | 33% / 2% |
| Cup reading used for 3 h only, then dropped | 7% / 7% | 9% / **70%** |
| **Cup read once at 16:00** | 7% / 7% | **8% / 18%** |

1. **The ammonia prompts are limited by the once-a-day cup, not by the sensors.** Even with perfect
   sensors, a third of "exchange water" prompts are wrong. The pod takes total ammonia at 11:00,
   near its post-feeding peak, and keeps using it all day while true ammonia falls and the afternoon
   pH rise multiplies the toxic share. Reading the cup twice did not help.
2. **Timing the cup read is the cheapest fix.** Reading at 16:00, near the afternoon pH peak and an
   hour after the second feeding, cut false ammonia prompts from 33% to 8%, at the cost of missing
   18% of real exceedances (mostly late-morning ones). Dropping a reading after 3 h is worse (70%
   missed). Which balance is right is a husbandry decision; the field protocol should state the
   chosen photo time, and the dashboard should show when the ammonia value was read.
3. **A fouled galvanic DO probe reads low, so the pod over-aerates.** After two weeks without
   recalibration, 22% of "aerate" prompts were unnecessary and 17% of chances to cut aeration were
   missed. That costs electricity rather than fish, but it argues for a weekly air-saturation check
   (field protocol step 1) during the 14-day run.
4. **Colour-chart resolution matters little** next to timing; pH error dominates the toxic fraction.
5. The pH-swing prompt is robust: a calibration offset cancels out in the day's swing.

## Assumptions

| Item | Value | Basis |
| --- | --- | --- |
| DO probe | ±0.2 mg/L SD; fouling −1%/day | typical galvanic probe; fouling rate assumed |
| pH electrode | uniform ±0.1 after 2-point calibration; drift 0.02/day when fouled | field protocol pass limit is 0.05; drift assumed |
| Temperature | uniform ±0.5 °C | DS18B20 datasheet |
| Camera read of the test cup | 15% of reading, or snapped to chart steps | uncalibrated; assumed |
| Pond | night DO floor 2.5–6 mg/L, afternoon rise 2–6 mg/L, pH 7.0–7.9 rising 0.2–1.1, 28.5 ± 2 °C | assumed for intensive tilapia ponds |
| Ammonia | 0.1–0.9 mg/L base plus feeding peaks 2–4 h after feeding | assumed |

The decision limits are the kit's own owner design values in `core.py`.
