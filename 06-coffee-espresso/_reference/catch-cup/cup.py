"""Parametric 53mm catch cup for the Lagom P64 (project 06-019).

Recreates the Option-O Multi-Purpose Grind Cup (58mm nose) with the nose resized for the
La Spaziale Mini Vivaldi II 53mm basket. All dimensions in mm; measured values from the
stock cup (2026-12-05) are noted. Run:  python cup.py  -> out/*.step, out/*.stl

Shoulder: a straight cone at SHOULDER_ANGLE from horizontal, replacing the earlier convex
spline whose ~35 deg approach left a near-horizontal ledge grounds sat on when the cup was
inverted to dump. The cone top is anchored at the existing neck (lip base), so steepening
the angle grows the cone DOWNWARD into the body; overall height, body, flange, floor and
neck are unchanged. 60 deg is the shallow end of the mass-flow hopper range (~60-75 deg).
"""

import math
from pathlib import Path

import cadquery as cq

# --- Fit (the only part that changes from the stock cup) -------------------------------
FIT_BORE = 53.3  # diameter the lip drops into (George: 53.3 is the usual 53mm standard)
CLEARANCE = 0.3  # per side, between lip and bore
LIP_OD = FIT_BORE - 2 * CLEARANCE  # 52.7; stock cup = 57.9 for 58mm baskets
LIP_H = 2.2  # straight band at the tip (measured)

# --- Stock cup, measured ----------------------------------------------------------------
H = 66.1  # overall height (re-measured 2026-12-05); UNCHANGED by the shoulder redesign
BODY_OD = 72.5  # F
BODY_H = 36.6  # G, base to flange underside
FLANGE_OD = 84.0  # D
FLANGE_T = 3.2  # E
BEVEL_BASE_OD = 72.8  # B
BEVEL_H = H - BODY_H - FLANGE_T - LIP_H  # 24.1; measured C (26) appears to include the lip
WALL = 2.1  # J: the stock cup is a ~2mm shell that follows the outside shape
BOTTOM_R = 3.0  # outer rounding of the bottom edge; ESTIMATE from photos
K = 60.8  # inside depth, lip to floor (STOCK; the redesign deepens it, see note below)
FLOOR = round(H - K - 0.4, 1)  # ~4.9; fixed by the body, which the redesign leaves alone

# --- Shoulder redesign (driving parameters) --------------------------------------------
SHOULDER_ANGLE = 60.0  # deg from horizontal; the driving parameter. Straight cone.
#   Stock-style spline was ~35 deg -> flat ledge. Steeper = better grounds release.
#   Cone top is anchored at the neck; the base climbs down the body as this increases.
SHOULDER_FILLET = 1.5  # mm round at the cone->lip knee (outer face). Keep SMALL: a large
#   fillet re-creates the flat band the redesign removes. 0 = sharp knee (fine on MJF).
MIN_BODY_STRAIGHT = 0.5  # mm of straight body that must remain between flange top and cone

# Recessed disc on the underside; because the cup is a shell it shows inside as a raised disc.
BASE_RECESS_D = 64.0  # ESTIMATE from photos (just inside the bottom rounding), not measured
BASE_RECESS_DEPTH = 0.4  # George: ~0.2-0.5; 0.4 = two 0.2mm layers

# --- Printability -----------------------------------------------------------------------
# Printed upright, the flange underside is a flat 5.75mm overhang. A 45-degree support
# chamfer under it prints without supports. Set to 0 to keep the stock square flange.
FLANGE_CHAMFER = 0.0  # stock is square (George's photos); 4.0 prints without supports

OUT = Path(__file__).parent / "out"


def profile_points():
    """Key heights (flange underside, shoulder base, lip base); cup upright, base at z=0."""
    z_fl = BODY_H
    z_bev = BODY_H + FLANGE_T
    z_lip = z_bev + BEVEL_H
    return z_fl, z_bev, z_lip


def cone_base_z(r_base, r_top, z_top):
    """z where a straight cone at SHOULDER_ANGLE, anchored at (r_top, z_top), reaches r_base."""
    return z_top - (r_base - r_top) * math.tan(math.radians(SHOULDER_ANGLE))


def _cone_to_lip(sk, r_base, z_base, r_lip, z_knee, z_top, fillet):
    """Append a straight cone (from the current point at (r_base, z_base)) up to the knee
    (r_lip, z_knee), an optional small tangent fillet, then the vertical lip to z_top.
    Returns the workplane sitting at (r_lip, z_top)."""
    if fillet <= 0:
        return sk.lineTo(r_lip, z_knee).lineTo(r_lip, z_top)
    # tangent arc between the cone line and the vertical lip, meeting at V=(r_lip, z_knee)
    vx, vy = r_lip, z_knee
    dr, dz = r_base - r_lip, z_base - z_knee  # unit dir from V back down the cone
    L = math.hypot(dr, dz)
    a = (dr / L, dz / L)
    b = (0.0, 1.0)  # up the lip
    half = math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1]))) / 2.0
    t = fillet / math.tan(half)  # V -> tangent-point distance
    ta = (vx + a[0] * t, vy + a[1] * t)  # tangent point on the cone
    tb = (vx + b[0] * t, vy + b[1] * t)  # tangent point on the lip
    bx, by = a[0] + b[0], a[1] + b[1]
    bl = math.hypot(bx, by)
    cx, cy = vx + bx / bl * fillet / math.sin(half), vy + by / bl * fillet / math.sin(half)
    mvl = math.hypot(vx - cx, vy - cy)
    mid = (cx + (vx - cx) / mvl * fillet, cy + (vy - cy) / mvl * fillet)  # arc midpoint
    return sk.lineTo(*ta).threePointArc(mid, tb).lineTo(r_lip, z_top)


def cup():
    z_fl, z_bev, z_lip = profile_points()
    r_body, r_fl, r_bev, r_lip = BODY_OD / 2, FLANGE_OD / 2, BEVEL_BASE_OD / 2, LIP_OD / 2
    ri_body, ri_lip = r_body - WALL, r_lip - WALL

    # Cone bases (outer wider span -> sits lower). Guard: it must not reach the flange.
    zo = cone_base_z(r_bev, r_lip, z_lip)  # outer cone base z
    zi = cone_base_z(ri_body, ri_lip, z_lip)  # inner cone base z
    a_max = math.degrees(math.atan((z_lip - z_bev) / (r_bev - r_lip)))
    assert zo > z_bev + MIN_BODY_STRAIGHT, (
        f"SHOULDER_ANGLE={SHOULDER_ANGLE} puts the cone base at z={zo:.2f}, into the flange/"
        f"body (flange top z={z_bev:.2f}). Max angle for this cup is ~{a_max:.1f} deg."
    )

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
    sk = sk.lineTo(r_fl, z_fl).lineTo(r_fl, z_bev).lineTo(r_bev, z_bev).lineTo(r_bev, zo)
    # straight 60deg cone up to the lip, with a small round at the knee
    sk = _cone_to_lip(sk, r_bev, zo, r_lip, z_lip, H, SHOULDER_FILLET)
    outer = sk.lineTo(0, H).close().revolve(360, (0, 0, 0), (0, 1, 0))

    # Inside follows the outside at WALL thickness. Sharp inner knee (no fillet) keeps the
    # bore == cone exit, so there is no internal ledge; the base recess shows as a raised disc.
    ri_r = max(BOTTOM_R - WALL, 0.5)  # inner floor corner follows the outer rounding
    assert r_rec < ri_body - ri_r and r_rec < r_body - BOTTOM_R, "recess overlaps the rounding"
    inner = (
        cq.Workplane("XZ")
        .moveTo(0, FLOOR + d)
        .lineTo(r_rec, FLOOR + d)
        .lineTo(r_rec, FLOOR)
        .lineTo(ri_body - ri_r, FLOOR)
        .threePointArc((ri_body - ri_r * (1 - k), FLOOR + ri_r * (1 - k)), (ri_body, FLOOR + ri_r))
        .lineTo(ri_body, zi)
        .lineTo(ri_lip, z_lip)
        .lineTo(ri_lip, H + 1)
        .lineTo(0, H + 1)
        .close()
        .revolve(360, (0, 0, 0), (0, 1, 0))
    )
    return outer.cut(inner), inner, {"cone_base_outer": zo, "cone_base_inner": zi, "a_max": a_max}


def test_ring(lip_od, height):
    """Short tube at a candidate lip OD. Height tells the rings apart."""
    return cq.Workplane("XY").circle(lip_od / 2).circle(lip_od / 2 - 2.0).extrude(height)


def main():
    OUT.mkdir(exist_ok=True)
    c, inner, info = cup()
    cq.exporters.export(c, str(OUT / "catch-cup-53.step"))
    cq.exporters.export(c, str(OUT / "catch-cup-53.stl"), tolerance=0.02, angularTolerance=0.1)
    # One file per ring: print services reject multi-body files as assemblies.
    for i, od in enumerate((52.7, 53.0, 53.3)):
        cq.exporters.export(test_ring(od, 4 + i), str(OUT / f"test-ring-{od:.1f}.stl"))
    bb = c.val().BoundingBox()
    cavity = inner.val().Volume() / 1000
    print(f"lip OD {LIP_OD:.1f}  bevel {BEVEL_H:.1f}  bbox {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}")
    print(f"shoulder angle {SHOULDER_ANGLE:.0f} deg  cone base z {info['cone_base_outer']:.1f} "
          f"(inner {info['cone_base_inner']:.1f}); max angle ~{info['a_max']:.1f} deg")
    print(f"material {c.val().Volume() / 1000:.1f} cm3  cavity {cavity:.1f} cm3  "
          f"(PETG ~{c.val().Volume() / 1000 * 1.27:.0f} g solid)")
    print(f"opening ID {LIP_OD - 2 * WALL:.1f}")


if __name__ == "__main__":
    main()
