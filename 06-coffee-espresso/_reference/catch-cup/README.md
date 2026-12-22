# 53mm catch cup model (06-019)

Parametric CadQuery model of the Option-O Multi-Purpose Grind Cup for the Lagom P64, with the nose
resized from 58mm to the Mini Vivaldi II's 53mm basket. The body, flange, floor and neck match the
stock cup as measured on 2026-12-05, so it still sits in the P64 the same way. Two deliberate
changes: the **lip** (52.7 for the 53mm basket) and the **shoulder** (a straight 60° cone instead of
the stock convex spline — see below).

## Build

```bash
uv venv -p 3.12 ~/.venvs/cadquery && VIRTUAL_ENV=~/.venvs/cadquery uv pip install cadquery
~/.venvs/cadquery/bin/python cup.py
```

Outputs in `out/`:

- `catch-cup-53.step`: import into the Onshape document linked from `06-019`.
- `catch-cup-53.stl`: print this one.
- `test-ring-52.7.stl`, `-53.0`, `-53.3`: three short rings at candidate lip diameters (4, 5 and 6mm
  tall so you can tell them apart). Optional: skipped for the first order (see `06-019`); useful if
  the 52.7 lip doesn't fit, to pick new `FIT_BORE` / `CLEARANCE` values before rebuilding.
- `cross-section.png`: half-section for a sanity check.

## Measurements (stock cup, mm)

| Dimension              | Value | Note                                              |
| ---------------------- | ----- | ------------------------------------------------- |
| Overall height         | 66.1  | re-measured; trusted over the bevel measurement   |
| Lip (tip band) height  | 2.2   |                                                   |
| Lip outside diameter   | 57.9  | stock, for 58mm baskets; this model uses 52.7     |
| Shoulder height        | 24.1  | from overall height; measured 26 included lip     |
| Shoulder base diameter | 72.8  |                                                   |
| Flange diameter        | 84.0  |                                                   |
| Flange thickness       | 3.2   |                                                   |
| Body diameter          | 72.5  |                                                   |
| Body height            | 36.6  |                                                   |
| Wall thickness         | 2.1   | thin shell following the outside                  |
| Inside depth           | 60.8  | sets the floor at ~4.9                            |
| Bottom edge rounding   | ~3    | estimate from photos                              |
| Base recess depth      | ~0.4  | George: 0.2–0.5; flat center disc                 |
| Base recess diameter   | 64?   | estimate from photos, not measured                |
| Basket top inside dia. | 53.8  | measured; model fits to the 53.3 standard instead |

## Choices to know about

- **Fit:** lip OD = 53.3 bore − 2 × 0.3 clearance = 52.7. Ordered directly at 52.7 without test
  rings; the first cup confirms the fit.
- **Square flange, like the stock cup.** Printed upright its underside is a flat 5.75mm overhang:
  use supports under the flange only, or set `FLANGE_CHAMFER = 4.0` for a 45° chamfer that prints
  without them (changes how the underside looks).
- **Shoulder (redesigned 2026-12-22):** a **straight cone at `SHOULDER_ANGLE` (default 60° from
  horizontal)** from the body up to the neck, with a small `SHOULDER_FILLET` (1.5mm) at the knee.
  The stock-style shoulder was a convex spline that flattened to ~35° near the neck; that shallow,
  near-horizontal band is the ledge grounds sat on when the cup was inverted to dump (George's
  2026-12-22 report). The cone top is **anchored at the existing neck** (lip base, z≈63.9), so
  overall height stays 66.1mm; steepening `SHOULDER_ANGLE` grows the cone **downward** into the body
  — at 60° the cone base lands at z≈46.5, still above the flange top (z≈39.8). An assertion fails if
  the angle would drive the cone base into the flange (max ~67° for this cup). Cost of the steeper
  wall is ~9cm³ of catch volume (cavity 213.7→204.3cm³); body, flange, floor and neck are untouched.
  Keep the fillet small: a large one re-creates the flat band. 60° is the shallow end of the
  mass-flow hopper range (~60–75°); steepen `SHOULDER_ANGLE` (up to ~67°, the assertion limit) if
  the first reprint still holds grounds — height and seating don't change.
- **Shell like the stock cup:** 2.1mm walls follow the outside (straight through the flange so
  nothing pockets under it). The floor is ~4.9mm, from the measured 60.8mm inside depth (George: the
  bottom feels thicker), with a 3mm rounded bottom edge.
- **Base recess:** a 0.4mm recessed disc underside that shows inside as a raised disc, like the
  stock cup. Diameter (64mm) is an estimate from a photo until measured.
- **Material:** first order is MJF PA12 (JLC3DP, see `06-019`). For FDM at home: PETG (food-contact
  friendlier than PLA, holds up to washing). Printed plastic is more static-prone than the anodized
  aluminum original; RDT helps.
- **FDM print:** upright on its base, supports under the flange only, 0.2mm layers, 4+ perimeters.
