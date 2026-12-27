# AmmoniaEye: 3D-printable parts

Dark holder for the test cuvette, with a cap that carries the camera and LED ring.

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `reagent_cup_holder.scad` (OpenSCAD 2021.01 or later). Board and sensor sizes are nominal: measure yours and edit the source before printing.

| File | Size X × Y × Z (mm) | Solid volume, before (cm³) | Revision 3 (cm³) | Saved |
|---|---|---|---|---|
| `stl/reagent_cup_holder.stl` | 36 × 36 × 53 | 37.4 | 21.7 | see note |
| `stl/camera_cap.stl` | 50 × 50 × 66 | n/a | 36.5 | see note |

**Revision 3 (2026-12-18):** a 3 mm light-tight sleeve round the cuvette, carried by eight rounded outer ribs and closed by a solid floor and rim band (the band sits on a cone, so nothing needs support), instead of a solid 7.8 mm wall. Bore, outside diameter, height and camera window are unchanged. Print in an opaque dark filament (black PETG) so the thinner sleeve still blocks stray light. Volumes are solid volumes; actual filament depends on infill. Checks: `parts_check.json` with the Oasis parts checker (`tools/parts_check/parts_check.py` in the oasisagritech-site repo).

## Printing

- Stage 1, bench and demo: PLA+, indoors only. It softens at about 55–60 °C: never outdoors or in a barn, and never left in a parked vehicle or closed trunk in a warm climate.
- Stage 2, field trial, once the geometry is settled: ASA for sun and barns, or PETG for shade. Set `material_profile` to `ASA_FIELD` or `PETG_FIELD` and export again; the STL files are `PLA_BENCH`.
- Guide: https://oasisagritech.org/designs/print-guide/

3D view: https://oasisagritech.org/designs/ammoniaeye/

Licence: CERN-OHL-P-2.0 (hardware).

**Added 2026-12-22 (CAD only, not printed):** `camera_cap.stl`, a light cap for a Raspberry Pi Camera Module 3 (four M2 holes, from its mechanical drawing) and a 16-LED ring (44.5 mm) fixed with tape inside. Print it top-down in black. The lens sits only a few centimetres from the sample, closer than the camera's stated 10 cm minimum focus, so the picture will be soft: check on the bench that colour readings still repeat.

**Changed 2026-12-22 (CAD only, not printed):** the cap is taller and takes a Camera Module 3 Wide, so the lens is at least 5 cm, its closest focus, from the sample. This replaces the earlier note about a soft picture. Lighting evenness is untested.
