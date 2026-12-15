# AmmoniaEye (PondBio) · software checks

15 December 2026 · Stage: Concept (TRL 2). These are software checks on synthetic data, not a hardware or field result.

**Tested function** — Freshwater ammonia calculation and export. All inputs are synthetic.

## Result

15 automated tests passed. At fixed temperature and total ammonia, the un-ionized fraction increased with pH. The export explicitly labels the nitrogen basis. The existing model also ran 50 repeats per setting with seed 20261215.

## Repeat the run

Run from this project directory using Python 3.13 and pytest. Use NumPy for sensor models and signal simulations, Pillow for AquaGreen, Node.js for browser parity and Drumline, and a C++17 compiler for firmware replay. The combined package includes the tested versions.

```
python -m pytest -q
python sim/replay_export.py synthetic-export.csv
python sim/pond_mc.py --runs 50 --seed 20261215 --output model.json
```

## Evidence still needed

Check sensor and test-kit agreement. The freshwater calculation excludes salinity effects.

Base revision before this release: [0d9d1a13b0](https://github.com/oasisagritech/oasis-ammoniaeye/commit/0d9d1a13b01dc932777224c5ea0a6d01eb4a300a). See [test log](software-evidence/run.txt).
