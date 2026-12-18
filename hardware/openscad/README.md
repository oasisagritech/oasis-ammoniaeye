# AmmoniaEye: 3D-printable parts

Dark cup holder with LED ring and camera seat.

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `reagent_cup_holder.scad` (OpenSCAD 2021.01 or later). Board and sensor sizes are nominal: measure yours and edit the source before printing.

| File | Size X × Y × Z (mm) | Solid volume, before (cm³) | Revision 3 (cm³) | Saved |
|---|---|---|---|---|
| `stl/reagent_cup_holder.stl` | 36 × 36 × 53 | 37.4 | 21.7 | 42% |

**Revision 3 (2026-12-18):** a 3 mm light-tight sleeve round the cuvette, carried by eight rounded outer ribs and closed by a solid floor and rim band (the band sits on a cone, so nothing needs support), instead of a solid 7.8 mm wall. Bore, outside diameter, height and camera window are unchanged. Print in an opaque dark filament (black PETG) so the thinner sleeve still blocks stray light. Volumes are solid volumes; actual filament depends on infill. Checks: `parts_check.json` with the Oasis parts checker (`tools/parts_check/parts_check.py` in the oasisagritech-site repo).

3D view: https://oasisagritech.org/designs/ammoniaeye/

Licence: CERN-OHL-P-2.0 (hardware).
