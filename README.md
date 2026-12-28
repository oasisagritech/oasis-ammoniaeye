# AmmoniaEye (PondBio)

**Concept (TRL 2)** · Freshwater ammonia calculation and export: software checked on synthetic data only ([checks and limits](SOFTWARE-EVIDENCE.md)). No physical build, real data or field trial yet.

AmmoniaEye (PondBio) is a pond or tank pod for intensive Nile tilapia, tilapia with mullet, fish plus duckweed systems, and brackish ponds fed with drainage water. It logs dissolved oxygen, pH, conductivity (salinity) and water temperature every 5 to 15 minutes, and once a day at 16:00 photographs standard ammonia and nitrite test cups with a small camera. From total ammonia, pH, temperature and salinity it calculates the toxic unionized ammonia fraction, and it shows simple prompts: aerate, skip a feeding, flush water or route it to the duckweed channels, check buffering, add salt against nitrite.

Because a night oxygen crash can kill a pond within hours, the pod also has an **offline alarm**: a siren on the pond bank, plus an SMS where there is mobile signal, when oxygen is low now, when the evening oxygen trend projects below 4 mg/L before dawn, when the water nears the tilapia temperature limits, or when a probe reading is missing. It sits between the Fish activity monitor and AquaGreen. It is not for black soldier fly larvae (that is FrassPulse).

**Stage: concept. No physical build, no real data, no field trial yet.** All numbers in the tests are made up to check the arithmetic. Part prices are filled only where a supplier page was read; the rest are blank or marked rough. The OpenSCAD file has been rendered but not sliced or printed.

## Contents
- `src/ammoniaeye/core.py` - the ammonia calculation and prompts
- `src/ammoniaeye/water.py` - salinity from conductivity, oxygen solubility and salinity correction, the night oxygen forecast, alarms, species profiles (tilapia, mullet, tilapia with mullet) and the chloride:nitrite check
- `src/ammoniaeye/export.py` - writes the shared Oasis export format (checked by [oasis-discovery](https://github.com/oasisagritech/oasis-discovery))
- `bom/parts_list.csv` - parts; prices filled only where a supplier page was read
- `hardware/openscad/reagent_cup_holder.scad` - editable mount, CAD rendered only
- `hardware/wiring.md` - how the parts connect
- `docs/FIELD_PROTOCOL.md` - how to run a first honest test
- `tests/` - `pytest -q`

## Known limits
- Numbers marked 'owner design value' come from the owner's spec and have not been validated in any field or bench test.
- Ammonia units: the calculation works in mg/L of nitrogen. It takes total ammonia nitrogen (TAN-N) and returns un-ionized ammonia nitrogen (NH3-N). Test kits report either "as N" or as NH3 or NH4, so convert the kit reading with `tan_as_n(value, "N" | "NH3" | "NH4")` first; published limits quoted as mg/L NH3 convert with `nh3_n_to_nh3()`. Mixing the bases is a 22-29% error. The conversion is only for kits that measure total ammonia; a kit or probe that already reports free (un-ionized) ammonia must not go through `unionized_nh3()`, which would apply the pH and temperature fraction a second time.
- Bad and old readings: a missing, infinite or negative reading never passes silently; `advice()` asks you to check that sensor and still runs the other checks. Pass `nh3_age_h` (hours since the ammonia test) and an ammonia test older than 24 hours (`NH3_STALE_H`) is flagged as stale, because pH and temperature change faster than the once- or twice-daily test.
- The decision limits in `core.py` (DO 4.0 and 5.5 mg/L, un-ionized ammonia 0.02 mg/L NH3-N, pH swing 0.5) are owner design values to be set for your species and pond, not published limits. The species profiles in `water.py` add published anchors where they exist (UF/IFAS FA27 for oxygen, El-Shafai et al. 2004 for tilapia ammonia, FAO for tilapia temperature, Vitukawalu et al. 2025 for tilapia salinity, SRAC 462 for nitrite) and say where none was found (mullet oxygen, ammonia and temperature).
- The unionized ammonia formula (Emerson et al. 1975) now takes salinity (Florida DEP correction, stated valid for 5-35 ppt). In brackish water it lowers the toxic share by about 7% at 10 ppt and 13% at 20 ppt, so leaving salinity out errs on the safe side.
- An oxygen probe that converts to mg/L as if the water were fresh reads about 11% high at 20 ppt. Send the salinity to the probe circuit, or use `water.correct_do_for_salinity()` for a probe that cannot take it.
- The night forecast is a straight line from the evening readings. In the simulation it missed a quarter of low nights and a third of its warnings were not needed (sim/README.md); the alarm on low oxygen now stays the main protection.
- The camera colour read of the test cup has not been calibrated; the bench test is what decides whether it works.
- Galvanic DO probes, pH electrodes and cameras foul and drift in muddy ponds; cleaning and re-calibration schedules are not yet known. The parts list now prefers an optical DO probe, which has no membrane or electrolyte; its listed accuracy (+-3% of full scale) has to be checked at 2-5 mg/L on the bench.
- pH, DO and conductivity probes in the same water can disturb each other (ground loop); every probe circuit goes on an electrically isolated carrier, and the bench test checks it.
- The alarm logic is written and tested in software only; there is no device code yet.
- Nothing has been built or measured yet.

Author: Hicham Haddad (ORCID 0009-0006-3958-1190), Oasis Agritech. Works offline; no cloud service.

## Cite
Haddad H. (2026). AmmoniaEye (PondBio) v0.2.0 [Software]. Oasis Agritech. https://doi.org/10.5281/zenodo.24876753

## Use of AI

Much of this repository (code, designs and documentation) was produced with generative AI tools, including Anthropic's Claude, OpenAI Codex and Google Gemini, under the direction of the author. Check anything here before you rely on it. See [AI-USE.md](.github/AI-USE.md) and [how generative AI was used](https://oasisagritech.org/pricing/#ai).

[`okh.toml`](okh.toml) lists where the parts list, build instructions and design files are, in the machine-readable Open Know-How format, so that open hardware search engines and reviewers (for example under DIN SPEC 3105) can find them.

## License

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (the CAD in [hardware/](hardware/) and the parts list in [bom/](bom/)): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE.txt](LICENSE-HARDWARE.txt).
- Documentation (this README and the other written guides, protocols and data sheets): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

The [`LICENSES/`](LICENSES/) folder and [`REUSE.toml`](REUSE.toml) record which licence covers each file, in the machine-readable [REUSE](https://reuse.software/) format. Security problems: see [SECURITY.md](.github/SECURITY.md). Contributions: see [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/openscad/`](hardware/openscad/). [Turn them in 3D](https://oasisagritech.org/designs/ammoniaeye/). CAD only: not yet sliced, printed or fit-checked.
