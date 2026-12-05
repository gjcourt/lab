"""Parametric 53mm catch cup for the Lagom P64 (project 06-019).

Recreates the Option-O Multi-Purpose Grind Cup (58mm nose) with the nose resized for the
La Spaziale Mini Vivaldi II 53mm basket. All dimensions in mm; measured values from the
stock cup (2026-12-05) are noted. Run:  python cup.py  -> out/*.step, out/*.stl
"""

from pathlib import Path

import cadquery as cq

# --- Fit (the only part that changes from the stock cup) -------------------------------
FIT_BORE = 53.3  # diameter the lip drops into (George: 53.3 is the usual 53mm standard)
CLEARANCE = 0.3  # per side, between lip and bore
LIP_OD = FIT_BORE - 2 * CLEARANCE  # 52.7; stock cup = 57.9 for 58mm baskets
LIP_H = 2.2  # straight band at the tip (measured)

# --- Stock cup, measured ----------------------------------------------------------------
H = 66.1  # overall height (re-measured 2026-12-05)
BODY_OD = 72.5  # F
BODY_H = 36.6  # G, base to flange underside
FLANGE_OD = 84.0  # D
FLANGE_T = 3.2  # E
BEVEL_BASE_OD = 72.8  # B
BEVEL_H = H - BODY_H - FLANGE_T - LIP_H  # 24.1; measured C (26) appears to include the lip
WALL = 2.1  # J: the stock cup is a ~2mm shell that follows the outside shape
K = 60.8  # inside depth, lip to floor (measured)
FLOOR = round(H - K - 0.4, 1)  # ~4.9; George: the bottom feels thicker than the walls
BOTTOM_R = 3.0  # outer rounding of the bottom edge; ESTIMATE from photos
SHOULDER_STRAIGHT = 12.0  # shoulder rises straight from the flange before curving in; ESTIMATE
SHOULDER_END = (-1, 0.7)  # direction the shoulder meets the lip; must be flatter than the chord to stay convex

# Recessed disc on the underside; because the cup is a shell it shows inside as a raised disc.
BASE_RECESS_D = 64.0  # ESTIMATE from photos (just inside the bottom rounding), not measured
BASE_RECESS_DEPTH = 0.4  # George: ~0.2-0.5; 0.4 = two 0.2mm layers

# --- Printability -----------------------------------------------------------------------
# Printed upright, the flange underside is a flat 5.75mm overhang. A 45-degree support
# chamfer under it prints without supports. Set to 0 to keep the stock square flange.
FLANGE_CHAMFER = 0.0  # stock is square (George's photos); 4.0 prints without supports

OUT = Path(__file__).parent / "out"


def profile_points():
    """Outer half-profile (r, z), cup upright, base at z=0, opening at the top."""
    z_fl = BODY_H
    z_bev = BODY_H + FLANGE_T
    z_lip = z_bev + BEVEL_H
    return z_fl, z_bev, z_lip


def cup():
    z_fl, z_bev, z_lip = profile_points()
    r_body, r_fl, r_bev, r_lip = BODY_OD / 2, FLANGE_OD / 2, BEVEL_BASE_OD / 2, LIP_OD / 2
    c = min(FLANGE_CHAMFER, r_fl - r_body)
    d = BASE_RECESS_DEPTH if BASE_RECESS_D > 0 else 0.0
    k = 0.7071  # sin/cos 45deg for arc midpoints
    assert d < FLOOR, "recess deeper than the floor"
    r_rec = BASE_RECESS_D / 2 if d else (r_body - 2 * WALL) / 2  # no recess: collinear points
    sk = (
        cq.Workplane("XZ")
        .moveTo(0, d)
        .lineTo(r_rec, d)
        .lineTo(r_rec, 0)
        .lineTo(r_body - BOTTOM_R, 0)
        .threePointArc((r_body - BOTTOM_R * (1 - k), BOTTOM_R * (1 - k)), (r_body, BOTTOM_R))
        .lineTo(r_body, z_fl - c)
    )
    if c:  # optional support chamfer under the flange
        sk = sk.lineTo(r_body + c, z_fl)
    sk = (
        sk.lineTo(r_fl, z_fl)
        .lineTo(r_fl, z_bev)
        .lineTo(r_bev, z_bev)
        .lineTo(r_bev, z_bev + SHOULDER_STRAIGHT)
        # convex shoulder: leaves the flange vertically, turns in toward the lip
        .spline([(r_lip, z_lip)], tangents=[(0, 1), SHOULDER_END], includeCurrent=True)
        .lineTo(r_lip, H)
        .lineTo(0, H)
        .close()
    )
    outer = sk.revolve(360, (0, 0, 0), (0, 1, 0))
    # Inside follows the outside at WALL thickness (radial; on the shoulder the true wall
    # thins toward ~WALL*cos(45deg) near the lip). Straight bore through the flange so no
    # pocket forms under it; the base recess shows up as a raised disc on the floor.
    ri_body, ri_lip = r_body - WALL, r_lip - WALL
    ri_r = max(BOTTOM_R - WALL, 0.5)  # inner floor corner follows the outer rounding
    assert r_rec < ri_body - ri_r and r_rec < r_body - BOTTOM_R, "recess overlaps the rounding"
    inner = (
        cq.Workplane("XZ")
        .moveTo(0, FLOOR + d)
        .lineTo(r_rec, FLOOR + d)
        .lineTo(r_rec, FLOOR)
        .lineTo(ri_body - ri_r, FLOOR)
        .threePointArc((ri_body - ri_r * (1 - k), FLOOR + ri_r * (1 - k)), (ri_body, FLOOR + ri_r))
        .lineTo(ri_body, z_bev + SHOULDER_STRAIGHT)
        .spline([(ri_lip, z_lip)], tangents=[(0, 1), SHOULDER_END], includeCurrent=True)
        .lineTo(ri_lip, H + 1)
        .lineTo(0, H + 1)
        .close()
        .revolve(360, (0, 0, 0), (0, 1, 0))
    )
    return outer.cut(inner)


def test_ring(lip_od, height):
    """Short tube at a candidate lip OD. Height tells the rings apart."""
    return cq.Workplane("XY").circle(lip_od / 2).circle(lip_od / 2 - 2.0).extrude(height)


def main():
    OUT.mkdir(exist_ok=True)
    c = cup()
    cq.exporters.export(c, str(OUT / "catch-cup-53.step"))
    cq.exporters.export(c, str(OUT / "catch-cup-53.stl"), tolerance=0.02, angularTolerance=0.1)
    rings = None
    for i, od in enumerate((52.7, 53.0, 53.3)):
        r = test_ring(od, 4 + i).translate((i * 60, 0, 0))
        rings = r if rings is None else rings.union(r)
    cq.exporters.export(rings, str(OUT / "test-rings-52.7-53.0-53.3.stl"))
    bb = c.val().BoundingBox()
    print(f"lip OD {LIP_OD:.1f}  bevel {BEVEL_H:.1f}  bbox {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}")
    print(f"volume {c.val().Volume() / 1000:.1f} cm3  (PETG ~{c.val().Volume() / 1000 * 1.27:.0f} g solid)")
    print(f"opening ID {LIP_OD - 2 * WALL:.1f}")


if __name__ == "__main__":
    main()
