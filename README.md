# AmmoniaEye (PondBio)

**Concept (TRL 2)** · Freshwater ammonia calculation and export: software checked on synthetic data only ([checks and limits](SOFTWARE-EVIDENCE.md)). No physical build, real data or field trial yet.

AmmoniaEye (PondBio) is a pond or tank pod for intensive Nile tilapia, fish plus duckweed systems, and shrimp or prawn ponds. It logs dissolved oxygen, pH and water temperature every 5 to 15 minutes, and once or twice a day photographs a standard ammonia test cup with a small camera. From total ammonia, pH and temperature it calculates the toxic unionized ammonia fraction, and it shows simple prompts: aerate, skip a feeding, flush water or route it to the duckweed channels, check buffering. It sits between the Fish activity monitor and AquaGreen. It is not for black soldier fly larvae (that is FrassPulse).

**Stage: concept. No physical build, no real data, no field trial yet.** All numbers in the tests are made up to check the arithmetic. Part prices are blank because they have not been checked. The OpenSCAD file has not been rendered, sliced or printed.

## Contents
- `src/ammoniaeye/core.py` - the calculation
- `src/ammoniaeye/export.py` - writes the shared Oasis export format (checked by [oasis-discovery](https://github.com/oasisagritech/oasis-discovery))
- `bom/parts_list.csv` - parts, no prices yet
- `hardware/openscad/reagent_cup_holder.scad` - editable mount, CAD drafted only
- `hardware/wiring.md` - how the parts connect
- `docs/FIELD_PROTOCOL.md` - how to run a first honest test
- `tests/` - `pytest -q`

## Known limits
- Numbers marked 'owner design value' come from the owner's spec and have not been validated in any field or bench test.
- Ammonia units: the calculation works in mg/L of nitrogen. It takes total ammonia nitrogen (TAN-N) and returns un-ionized ammonia nitrogen (NH3-N). Test kits report either "as N" or as NH3 or NH4, so convert the kit reading with `tan_as_n(value, "N" | "NH3" | "NH4")` first; published limits quoted as mg/L NH3 convert with `nh3_n_to_nh3()`. Mixing the bases is a 22-29% error. The conversion is only for kits that measure total ammonia; a kit or probe that already reports free (un-ionized) ammonia must not go through `unionized_nh3()`, which would apply the pH and temperature fraction a second time.
- Bad and old readings: a missing, infinite or negative reading never passes silently; `advice()` asks you to check that sensor and still runs the other checks. Pass `nh3_age_h` (hours since the ammonia test) and an ammonia test older than 24 hours (`NH3_STALE_H`) is flagged as stale, because pH and temperature change faster than the once- or twice-daily test.
- The decision limits in `core.py` (DO 4.0 and 5.5 mg/L, un-ionized ammonia 0.02 mg/L NH3-N, pH swing 0.5) are owner design values to be set for your species and pond, not published limits.
- The unionized ammonia formula (Emerson et al. 1975, freshwater) ignores salinity; for shrimp or brackish ponds it needs a salinity correction that is not included.
- The camera colour read of the test cup has not been calibrated; the bench test is what decides whether it works.
- Galvanic DO probes, pH electrodes and cameras foul and drift in muddy ponds; cleaning and re-calibration schedules are not yet known.
- A pH electrode and a DO probe in the same water can disturb each other (ground loop); the bench test checks this and a pH signal isolator may be needed.
- Nothing has been built or measured yet.

Author: Hicham Haddad (ORCID 0009-0006-3958-1190), Oasis Agritech. Works offline; no cloud service.

## Cite
Haddad H. (2026). AmmoniaEye (PondBio) v0.2.0 [Software]. Oasis Agritech. https://doi.org/10.5281/zenodo.24876753

## License

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (the CAD in [hardware/](hardware/) and the parts list in [bom/](bom/)): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE.txt](LICENSE-HARDWARE.txt).
- Documentation (this README and the other written guides, protocols and data sheets): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/openscad/`](hardware/openscad/). [Turn them in 3D](https://oasisagritech.org/designs/ammoniaeye/). CAD only: not yet sliced, printed or fit-checked.
