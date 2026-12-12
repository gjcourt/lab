"""Packaging prototype of the 07-011 rolling chassis (draft 2, chosen parts + aero).

This is a LAYOUT model, not an engineered frame: it checks that the driver,
4 Tesla Model S modules, motor, controller and wheels fit inside the spec's
wheelbase and track, and estimates mass, weight distribution and CG height.
Tube sizes, nodes and suspension points are placeholders to be replaced in
spec Phase 2 (frame FEA, kinematics).

Coordinates (mm): x rearward from the front axle, y to the left, z up from
the ground.  Run: ~/.venvs/cadquery/bin/python chassis.py
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent / "out"

# --- Spec targets (design-spec.md R3, D3) ---------------------------------
WHEELBASE = 1750.0  # R3 top end; George OK with a longer car (2026-12-06)
TRACK_F = 1250.0  # R3: 1200-1250
TRACK_R = 1200.0
TIRE_OD = 521.0  # 20.5 x 7.0-13 class tire (D3 = 13" assumed)
TIRE_W = 180.0
WHEEL_R = TIRE_OD / 2

# --- Battery: 4 x Tesla Model S module (battery-options.md, EV West spec) --
MOD_L, MOD_W, MOD_T = 665.5, 302.3, 78.7  # 26.2 x 11.9 x 3.1 in
MOD_MASS = 25.0  # 55 lb
N_MOD = 4

# --- Motor/controller: Motenergy ME1616 + Sevcon Gen4 Size 6 (motor-options.md)
# ME1616: 11 x 11 in face, 7.0 in long, 53 lb (Electric MotorSport page).
# Modelled as a 280 mm cylinder; Sevcon Gen4 Size 6 = 4.6 kg (Gen4 manual) on a
# 330 x 280 mm finned heatsink (manual's long-term rating note); +2 kg heatsink est.
MOTOR_D, MOTOR_L, MOTOR_MASS = 280.0, 178.0, 24.0
CTRL_DIMS, CTRL_MASS = (330.0, 280.0, 90.0), 6.6

# --- Placeholders (NOT sourced; replace once D6 is decided) ----------------
# Driver (D6): the car must fit drivers 5'7" to 6'2" (1702-1880 mm), up to
# 220 lb (100 kg) (George, 2026-12-05). Seated height, leg length and hip width
# are DERIVED from stature with typical adult proportions, not measured.
# The frame is sized for the largest driver; the fit check runs both ends.
DRIVERS = {
    "small (5'7\", 200 lb)": (1702.0, 91.0, 215.0),  # stature mm, mass kg, seated hip half-width mm (est.)
    "large (6'2\", 220 lb)": (1880.0, 100.0, 225.0),
}
STATURE, DRIVER_MASS, HIP_HALF = DRIVERS["large (6'2\", 220 lb)"]  # set per driver by set_driver()
FRAME_HIP_HALF = max(h for _, _, h in DRIVERS.values())  # cockpit width uses the widest driver
SEATED_FRAC, LEG_FRAC = 0.52, 0.59  # seat-to-head-top and hip-to-sole as fractions of stature (est.)
HELMET_R = 150.0

LAYOUTS = ("rear_stack", "side_pods")
LAYOUT = "rear_stack"  # set by main()
TUBE_D = 25.4  # 1.0 in OD; walls per FS T 3.2 by member role (frame_fea.py)
FRAME_MASS_KG = 62.5  # frame_fea.py sized result (50.0 kg tube, after lighten.py) incl. 25% for nodes and brackets
FLOOR_Z = 60.0  # frame bottom rail height (ground clearance placeholder)
SEAT_RAISE = 10.0  # seat and side-pod modules lifted to clear the floor diagonals (DIAG) with a tray under them


@dataclass
class Part:
    name: str
    solid: cq.Shape
    mass: float  # kg
    color: str


def box(x0, x1, y0, y1, z0, z1) -> cq.Shape:
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def tube(p, q, d=TUBE_D) -> cq.Shape:
    a, b = cq.Vector(*p), cq.Vector(*q)
    return cq.Solid.makeCylinder(d / 2, (b - a).Length, a, (b - a).normalized())


def cyl_y(cx, cy, cz, r, w) -> cq.Shape:
    """Cylinder with its axis along y, centred at (cx, cy, cz)."""
    return cq.Solid.makeCylinder(r, w, cq.Vector(cx, cy - w / 2, cz), cq.Vector(0, 1, 0))


def cyl_x(cx, cy, cz, r, l) -> cq.Shape:
    return cq.Solid.makeCylinder(r, l, cq.Vector(cx - l / 2, cy, cz), cq.Vector(1, 0, 0))


def mirror(pts):
    return [(x, -y, z) for x, y, z in pts]


# --- Frame: node list (half-width y) and members ---------------------------
# Stations along x: front bulkhead, front hoop, main hoop, rear bulkhead.
X_BH, X_FH, X_MH, X_RB = -585.0, 420.0, 1160.0, WHEELBASE + 200
RECLINE_DEG = 28.0  # seat-back recline from vertical (FSAE cars are often 30+)
MH_TOP_Z = 1100.0  # main hoop top; set from the 6'2" helmet line (FS T 3.x, >= 50 mm)
SHOULDER_Z = 715.0 + SEAT_RAISE  # shoulder-harness bar height (est.; set from real driver shoulders)
HARNESS_Y = 102.0
TRUSS_Y = 150.0  # harness-truss plane behind the hoop: clears the chain (y 95) and motor
BRACE_X = 1560.0  # where the main hoop braces land on the upper rear rail
FRONT_LO_Z, FRONT_HI_Z = 95.0, 335.0  # front-box rails at the wishbone inboard heights
FRONT_HI_DY = 50.0  # upper front rail stands out to the upper-arm pickups (suspension.py dyu)
REAR_PICK_Z = 353.0  # rear upper-arm pickup height on the rear verticals
BRACE_DROP = 40.0  # brace attaches this far below the hoop top (FS T 3.11.3: <= 160 mm)
NODES = {
    # front bulkhead
    "bh_lo": (X_BH, 160, FLOOR_Z),
    "bh_hi": (X_BH, 160, 380),
    # front hoop
    "fh_lo": (X_FH, 300, FLOOR_Z),
    "fh_mid": (X_FH, 300, 330),
    "fh_top": (X_FH, 220, 700),  # at or above the steering-wheel top; narrower puts the hoop braces into the legs
    # main hoop
    "mh_lo": (X_MH, 380, FLOOR_Z),
    "mh_mid": (X_MH, 380, 330),
    "mh_top": (X_MH, 150, MH_TOP_Z),  # narrowed 260 -> 150 (George, 2026-12-06): -0.35 kg, +1% torsion, legs 96 mm off the helmet
    # rear frame (around battery and motor)
    "rb_lo": (X_RB, 330, 135.0),
    "rb_hi": (X_RB, 330, 480),
    "ra_lo": (WHEELBASE - 70, 380, 135.0),  # just ahead of the axle so the halfshafts pass; lower-arm pickups
    "ra_hi": (WHEELBASE - 70, 380, 480),
}
MEMBERS = [
    ("bh_lo", "bh_hi"),
    # front box: suspension pickup stations at x -200 (ff), 0 (fa), +200 (fr) so every wishbone
    # leg and the rocker land on a triangulated node (suspension.py)
    ("bh_lo", "ff_lo"),
    ("ff_lo", "fa_lo"),
    ("fa_lo", "fr_lo"),
    ("fr_lo", "fh_lo"),
    ("bh_hi", "ff_hi"),
    ("ff_hi", "fa_hi"),
    ("fa_hi", "fr_hi"),
    ("fr_hi", "fh_mid"),
    ("ff_lo", "ff_hi"),
    ("fa_lo", "fa_hi"),
    ("fr_lo", "fr_hi"),
    ("bh_lo", "ff_hi"),  # side diagonals (Warren), also the bulkhead support diagonals
    ("ff_lo", "fa_hi"),
    ("fa_lo", "fr_hi"),
    ("fr_lo", "fh_mid"),
    ("rkf", "ff_hi"),  # front rocker tower
    ("rkf", "fa_hi"),
    ("rkf", "fr_hi"),
    ("bh_hi", "fh_top"),  # front hoop bracing
    ("fh_lo", "fh_mid"),
    ("fh_mid", "fh_top"),
    ("fh_lo", "sm_lo"),  # lower side rail, split at the side-impact mid station
    ("sm_lo", "mh_lo"),
    ("fh_mid", "sm_hi"),  # side impact upper
    ("sm_hi", "mh_mid"),
    ("sm_lo", "sm_hi"),  # side impact vertical
    ("fh_lo", "sm_hi"),  # side impact diagonals (Warren)
    ("sm_hi", "mh_lo"),
    ("mh_lo", "mh_mid"),
    ("mh_mid", "mh_sh"),  # main hoop, split at the shoulder-harness bar
    ("mh_sh", "mh_br"),
    ("mh_br", "mh_top"),
    ("mh_br", "rbr"),  # main hoop brace (FS T 3.11)
    ("mh_lo", "rll"),  # lower rear rail, split at the brace station
    ("rll", "ra_lo"),
    ("mh_mid", "rbr"),
    ("rbr", "ra_hi"),
    ("ra_lo", "ram"),  # rear verticals split at the upper-arm pickups
    ("ram", "ra_hi"),
    ("ra_lo", "rb_lo"),
    ("ra_hi", "rb_hi"),
    ("rb_lo", "rbm"),
    ("rbm", "rb_hi"),
    ("ram", "rbm"),  # rail at the upper-arm pickup height
    ("mh_lo", "rbr"),  # triangulates the brace foot back to the hoop (T 3.11.5)
    ("rbr", "ra_lo"),
    ("mh_sh", "hb"),  # shoulder-harness bar: hoop leg to harness mount
    ("mh_lo", "mlc"),  # main hoop base cross, split at the harness-mount line
    ("rbr", "rc"),  # rear upper cross, split at the harness-mount line
    ("hb", "rc"),  # harness-bar braces: a side-view triangle hb-rc-mlc (T 5.5.1)
    ("hb", "mlc"),
    ("rc", "mlc"),
    ("rc", "mh_mid"),  # grounds the brace foot fore-aft back to the hoop
    ("rc", "ra_hi_X"),  # top-plane diagonal across the rear box (to the far side)
    ("hb", "mh_lo"),  # cross-car diagonal in the main hoop plane (behind the seat)
    ("rc", "ra_lo"),  # carries harness-brace lift straight to the rear pickups
    ("ra_lo", "rbm"),  # rear box side diagonals; these clear the halfshafts
    ("ram", "rb_hi"),
    ("rkr", "ra_hi"),  # rear rocker tower
    ("rkr", "rbr"),
    ("rkr", "rb_hi"),
]
# Cockpit floor zig-zag (one tube per bay, not mirrored): without it the floor bays carry shear by
# bending and were the most-stressed tubes in the frame (174 MPa); with it they drop below 100 MPa
# for no net mass once the frame is re-sized (George, 2026-12-06).
DIAG = [("fh_lo_L", "sm_lo_R"), ("sm_lo_R", "mh_lo_L")]
CROSS = ["bh_lo", "bh_hi", "ff_lo", "fa_lo", "fr_lo", "fh_lo", "fh_mid", "fh_top", "sm_lo", "mlc", "hb", "mh_top", "rc", "ra_lo", "ra_hi", "rb_lo", "rb_hi"]


def nodes() -> dict:
    n = dict(NODES)
    if LAYOUT == "side_pods":
        # widen the cockpit so two edge-on modules fit each side of the driver
        w = FRAME_HIP_HALF + 2 * MOD_T + 6 + TUBE_D / 2 + 15
        for k in ("fh_lo", "fh_mid", "mh_lo", "mh_mid"):
            x, _, z = n[k]
            n[k] = (x, w, z)
    # front pickup stations on the lower and upper rails, set to the wishbone inboard heights
    for st, xs in (("ff", -200.0), ("fa", 0.0), ("fr", 200.0)):
        for k, (a, b), z in (("lo", ("bh_lo", "fh_lo"), FRONT_LO_Z), ("hi", ("bh_hi", "fh_mid"), FRONT_HI_Z)):
            (xa, ya, _), (xb, yb, _) = n[a], n[b]
            dy = FRONT_HI_DY if k == "hi" else 0.0
            n[f"{st}_{k}"] = (xs, ya + (yb - ya) * (xs - xa) / (xb - xa) + dy, z)
    # rocker towers (pivots from suspension.py)
    n["rkf"] = (0.0, n["fa_hi"][1] - 10, 430.0)
    n["ram"] = (n["ra_lo"][0], n["ra_lo"][1], REAR_PICK_Z)
    n["rbm"] = (n["rb_lo"][0], n["rb_lo"][1], REAR_PICK_Z)
    n["rkr"] = (WHEELBASE - 70, n["ra_hi"][1] - 40, 540.0)
    # side-impact mid station on the lower and upper side rails
    for k, (a, b) in (("sm_lo", ("fh_lo", "mh_lo")), ("sm_hi", ("fh_mid", "mh_mid"))):
        (xa, ya, za), (xb, yb, zb_) = n[a], n[b]
        n[k] = ((xa + xb) / 2, (ya + yb) / 2, (za + zb_) / 2)
    # shoulder-harness bar across the main hoop (FS T 3.2 hoop-grade tube)
    (xm, ym, zm), (_, yt, zt) = n["mh_mid"], n["mh_top"]
    zs = SHOULDER_Z
    n["mh_sh"] = (xm, ym + (yt - ym) * (zs - zm) / (zt - zm), zs)
    n["hb"] = (xm, HARNESS_Y, zs)
    n["mlc"] = (xm, TRUSS_Y, n["mh_lo"][2])  # shoulder-harness mounts, 2 x HARNESS_Y apart (T 5.5.4: 180-230)
    # main hoop brace: attach point on the hoop leg, foot on the upper rear rail
    (xm, ym, zm), (_, yt, zt) = n["mh_mid"], n["mh_top"]
    zb = zt - BRACE_DROP
    n["mh_br"] = (xm, ym + (yt - ym) * (zb - zm) / (zt - zm), zb)
    (_, ya, za), (xr, yr, zr) = n["mh_mid"], n["ra_hi"]
    f = (BRACE_X - xm) / (xr - xm)
    n["rbr"] = (BRACE_X, ya + (yr - ya) * f, za + (zr - za) * f)
    n["rc"] = (BRACE_X, TRUSS_Y, n["rbr"][2])
    (xl, yl, zl), (xa2, ya2, za2) = n["mh_lo"], n["ra_lo"]
    f = (BRACE_X - xl) / (xa2 - xl)
    n["rll"] = (BRACE_X, yl + (ya2 - yl) * f, zl + (za2 - zl) * f)
    x, y, z = n["ra_hi"]
    n["ra_hi_X"] = (x, -y, z)  # mirror target: "_X" members cross to the other side
    return n


def side_node(n: dict, k: str) -> tuple[float, float, float]:
    """Node "name_L" / "name_R" from nodes() (which holds the left side)."""
    x, y, z = n[k[:-2]]
    return (x, y if k.endswith("_L") else -y, z)


def frame() -> tuple[cq.Shape, float]:
    NODES = nodes()
    tubes, length = [], 0.0
    for side in (1, -1):
        def n(k):
            x, y, z = NODES[k]
            return (x, side * y, z)

        for a, b in MEMBERS:
            tubes.append(tube(n(a), n(b)))
            length += math.dist(n(a), n(b))
    for k in CROSS:
        x, y, z = NODES[k]
        tubes.append(tube((x, y, z), (x, -y, z)))
        length += 2 * y
    for a, b in DIAG:
        pa, pb = (side_node(NODES, k) for k in (a, b))
        tubes.append(tube(pa, pb))
        length += math.dist(pa, pb)
    # Sized by frame_fea.py (2026-12-06): 48.2 kg of tube, +25% for nodes, gussets, brackets
    mass = FRAME_MASS_KG
    return cq.Compound.makeCompound(tubes), mass


def battery() -> list[Part]:
    """rear_stack: flat, stacked 4 high across the car behind the main hoop.
    side_pods: standing on their long edge, two each side of the driver."""
    parts = []
    if LAYOUT == "side_pods":
        x1 = X_MH - 20
        x0 = x1 - MOD_L
        z0 = FLOOR_Z + SEAT_RAISE + 15
        i = 0
        for s in (1, -1):
            for k in range(2):
                y_in = FRAME_HIP_HALF + k * (MOD_T + 6)
                y0, y1 = sorted((s * y_in, s * (y_in + MOD_T)))
                i += 1
                parts.append(Part(f"module {i}", box(x0, x1, y0, y1, z0, z0 + MOD_W), MOD_MASS, "#c0392b"))
        return parts
    x0 = X_MH + 40
    z0 = FLOOR_Z + 20
    for i in range(N_MOD):
        z = z0 + i * (MOD_T + 6)
        parts.append(
            Part(f"module {i + 1}", box(x0, x0 + MOD_W, -MOD_L / 2, MOD_L / 2, z, z + MOD_T), MOD_MASS, "#c0392b")
        )
    return parts


# --- Chosen parts (draft 1, 2026-12-06) -------------------------------------
# Final drive (drivetrain-options.md): #520 chain, 12T:72T (6.0:1); Taylor MK4
# diff raised DIFF_RAISE above the hub line. Pitch dia = p / sin(180/N).
CHAIN_P = 15.875
SPROCKET_F = CHAIN_P / math.sin(math.pi / 12)  # ~61 mm
SPROCKET_R = CHAIN_P / math.sin(math.pi / 72)  # ~364 mm
DIFF_RAISE = 40.0
DIFF_Z = WHEEL_R + DIFF_RAISE
CHAIN_Y = 95.0  # chain plane, left of centre
CHAIN_C = 360.0  # motor-to-diff centre distance (est.); motor clears the firewall
# Brakes (chassis-parts-options.md): Wilwood GP200 on a ~230 mm rotor (est. to clear a 13" rim)
ROTOR_D = 230.0
RIM_R = 168.0  # 13" bead seat radius
# Dampers: Ohlins TTX25 FSAE, 200 mm eye to eye, ~50 mm body
DAMPER_L, DAMPER_D = 200.0, 50.0


def frame_y(x: float, lo: bool = True) -> float:
    """Frame half-width at station x on the lower (or mid) rail, interpolated between nodes."""
    n = nodes()
    pts = [("bh_lo" if lo else "bh_hi"), ("fh_lo" if lo else "fh_mid"), ("mh_lo" if lo else "mh_mid"),
           ("ra_lo" if lo else "ra_hi"), ("rb_lo" if lo else "rb_hi")]
    xs = [(n[k][0], n[k][1]) for k in pts]
    for (x0, y0), (x1, y1) in zip(xs, xs[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return xs[0][1] if x < xs[0][0] else xs[-1][1]


def motor_x() -> float:
    return WHEELBASE - CHAIN_C


def drivetrain() -> list[Part]:
    mx = motor_x()
    # ME1616: shaft on y, body to the right of the chain plane
    motor = Part("motor ME1616", cyl_y(mx, CHAIN_Y - 25 - MOTOR_L / 2, DIFF_Z, MOTOR_D / 2, MOTOR_L), MOTOR_MASS, "#2c3e50")
    diff_body = cyl_y(WHEELBASE, 0, DIFF_Z, 65, 150)
    sprocket_r = cyl_y(WHEELBASE, CHAIN_Y, DIFF_Z, SPROCKET_R / 2, 6)
    sprocket_f = cyl_y(mx, CHAIN_Y, DIFF_Z, SPROCKET_F / 2, 6)
    diff = Part("diff Taylor MK4 + 72T sprocket", cq.Compound.makeCompound([diff_body, sprocket_r]), 6.0, "#7f8c8d")
    # chain: two straight runs tangent to both sprockets (same height centres)
    rf, rr = SPROCKET_F / 2, SPROCKET_R / 2
    a = math.asin((rr - rf) / CHAIN_C)
    runs = []
    for s in (1, -1):
        p = (mx - rf * math.sin(a), CHAIN_Y, DIFF_Z + s * rf * math.cos(a))
        q = (WHEELBASE - rr * math.sin(a), CHAIN_Y, DIFF_Z + s * rr * math.cos(a))
        runs.append(tube(p, q, 9))
    chain = Part("#520 chain + 12T sprocket", cq.Compound.makeCompound(runs + [sprocket_f]), 1.5, "#555555")
    # halfshafts with tripod housings, diff to hub (hubs sit on the wheel centre line)
    hub_y = TRACK_R / 2 - 110
    shafts = []
    for s in (1, -1):
        shafts.append(tube((WHEELBASE, s * 75, DIFF_Z), (WHEELBASE, s * hub_y, WHEEL_R), 28))
        shafts.append(cyl_y(WHEELBASE, s * 95, DIFF_Z, 45, 50))
    axles = Part("halfshafts + tripods", cq.Compound.makeCompound(shafts), 7.0, "#95a5a6")
    cx, cy, cz = CTRL_DIMS
    ctrl = Part(
        "controller Sevcon Gen4 S6",
        box(BRACE_X + 40, BRACE_X + 40 + cy, -cx / 2, cx / 2, 500, 500 + cz),  # on top of the rear box
        CTRL_MASS,
        "#8e44ad",
    )
    return [motor, diff, chain, axles, ctrl]


def corners() -> list[Part]:
    import suspension  # late import: suspension.py imports this module

    hp = suspension.corners()
    parts, links = [], []
    for x, track, tag in ((0.0, TRACK_F, "front"), (WHEELBASE, TRACK_R, "rear")):
        y_lo, y_hi = frame_y(x, True), frame_y(x, False)
        for s in (1, -1):
            side = "L" if s > 0 else "R"
            yc = s * track / 2
            tire = cyl_y(x, yc, WHEEL_R, WHEEL_R, TIRE_W).cut(cyl_y(x, yc, WHEEL_R, RIM_R, TIRE_W + 2))
            rim = cyl_y(x, yc, WHEEL_R, RIM_R, TIRE_W - 10).cut(cyl_y(x, yc, WHEEL_R, RIM_R - 6, TIRE_W))
            face = cyl_y(x, yc + s * 50, WHEEL_R, RIM_R - 6, 6)
            parts.append(Part(f"{tag} tire {side}", tire, 5.5,  # 20.5x7-13 slick ~12 lb (est.)
                               "#1b1b1b"))
            parts.append(Part(f"{tag} wheel {side}", cq.Compound.makeCompound([rim, face]), 3.6,  # 13x7 aluminium ~8 lb (est.)
                               "#b0b6ba"))
            # upright (outsourced/Pegasus), hub, rotor, caliper
            uy = yc - s * 70
            upright = box(x - 35, x + 35, uy - 18, uy + 18, WHEEL_R - 125, WHEEL_R + 125)
            hub = cyl_y(x, yc - s * 30, WHEEL_R, 45, 60)
            rotor = cyl_y(x, yc - s * 15, WHEEL_R, ROTOR_D / 2, 7)
            caliper = box(x + 60, x + 110, yc - s * 15 - 30, yc - s * 15 + 30, WHEEL_R + 50, WHEEL_R + 105)
            parts.append(Part(f"{tag} upright+hub {side}", cq.Compound.makeCompound([upright, hub]), 3.5, "#95a5a6"))
            parts.append(Part(f"{tag} brake {side}", cq.Compound.makeCompound([rotor, caliper]), 1.7, "#d35400"))
            # links from suspension.py's hard points (left corner, mirrored for the right)
            cn = hp[tag]
            m = (lambda p, s=s: (p[0], s * p[1], p[2]))
            arms = [tube(m(cn.lf), m(cn.lbj), 19), tube(m(cn.lr), m(cn.lbj), 19),
                    tube(m(cn.uf), m(cn.ubj), 19), tube(m(cn.ur), m(cn.ubj), 19)]
            push = tube(m(cn.push_o), m(cn.rocker), 16)
            parts.append(Part(f"{tag} wishbones+pushrod {side}", cq.Compound.makeCompound(arms + [push]), 3.0, "#bdc3c7"))
            rocker = m(cn.rocker)
            dx0 = rocker[0] + (30 if tag == "front" else -30)
            dx1 = dx0 + (DAMPER_L if tag == "front" else -DAMPER_L)
            damper = tube((dx0, rocker[1], rocker[2] + 10), (dx1, rocker[1], rocker[2] + 10), DAMPER_D)
            rk = box(rocker[0] - 30, rocker[0] + 30, rocker[1] - 6, rocker[1] + 6, rocker[2] - 30, rocker[2] + 30)
            parts.append(Part(f"{tag} damper+rocker {side}", cq.Compound.makeCompound([damper, rk]), 0.9, "#f1c40f"))
            links.append(tube(m(cn.tri), m(cn.tro), 16))
    # steering: Kaz rack ahead of the front axle; rear toe links to the frame
    f = hp["front"]
    rack = tube((f.tri[0], -f.tri[1], f.tri[2]), tuple(f.tri), 40)
    parts.append(Part("steering rack (Kaz) + tie rods, rear toe links", cq.Compound.makeCompound([rack] + links), 3.0, "#16a085"))
    return parts


TORSO_DIR = cq.Vector(math.sin(math.radians(RECLINE_DEG)), 0, math.cos(math.radians(RECLINE_DEG)))
HIP = (X_MH - 465, 0, FLOOR_Z + SEAT_RAISE + 120)  # shoulders stay ahead of the main hoop at this recline
CHEST_D = 260.0  # torso depth front-to-back (est.)
LEG_DIR = cq.Vector(-1, 0, 0.18).normalized()
WHEEL_C = cq.Vector(X_FH + 140, 0, 560)


def set_driver(key: str) -> None:
    global STATURE, DRIVER_MASS, HIP_HALF
    STATURE, DRIVER_MASS, HIP_HALF = DRIVERS[key]


def seated_height() -> float:
    return SEATED_FRAC * STATURE


def leg_len() -> float:
    return LEG_FRAC * STATURE


def head_center() -> cq.Vector:
    return cq.Vector(*HIP) + TORSO_DIR * (seated_height() - 2 * HELMET_R + 40)


def feet_x() -> float:
    return HIP[0] + LEG_DIR.x * leg_len()


def driver_and_controls() -> list[Part]:
    # Seated envelope from STATURE (D6), two legs so the steering column passes between them.
    th = seated_height() - 2 * HELMET_R
    torso = cq.Solid.makeBox(CHEST_D, 2 * (HIP_HALF - 15), th, cq.Vector(HIP[0] - CHEST_D / 2, -(HIP_HALF - 15), HIP[2]))
    torso = torso.rotate(cq.Vector(*HIP), cq.Vector(HIP[0], 1, HIP[2]), math.degrees(math.atan2(TORSO_DIR.x, TORSO_DIR.z)))
    head = cq.Solid.makeSphere(HELMET_R, head_center(), angleDegrees1=-90, angleDegrees2=90)
    legs = [cq.Solid.makeCylinder(75, leg_len(), cq.Vector(HIP[0], s * 105, HIP[2]), LEG_DIR) for s in (1, -1)]
    driver = Part("driver envelope (derived)", cq.Compound.makeCompound([torso, head] + legs), DRIVER_MASS, "#2980b9")
    wheel = cq.Solid.makeCylinder(130, 25, WHEEL_C, cq.Vector(1, 0, 0.3).normalized())
    column = tube(tuple(WHEEL_C), (-70, 0, 190), 20)
    qr = cyl_x(WHEEL_C.x - 30, 0, WHEEL_C.z - 10, 30, 40)
    steer = Part("steering wheel + QR + column", cq.Compound.makeCompound([wheel, column, qr]), 3.5, "#34495e")
    # pedal box on a plate that bolts to the floor rails at several stations (~100 mm travel)
    fx = feet_x()
    plate = box(fx - 170, fx + 20, -150, 150, FLOOR_Z + 12, FLOOR_Z + 22)
    pedals = [box(fx - 40, fx - 15, y - 30, y + 30, FLOOR_Z + 22, FLOOR_Z + 300) for y in (-60, 70)]
    mcs = [cyl_x(fx - 120, y, FLOOR_Z + 120, 18, 120) for y in (-90, -30)]
    pedal = Part("pedal box (GP200 MCs, balance bar)", cq.Compound.makeCompound([plate] + pedals + mcs), 5.0, "#e74c3c")
    # seat: base and reclined back panel
    base = box(HIP[0] - 150, HIP[0] + 120, -(HIP_HALF - 10), HIP_HALF - 10, FLOOR_Z + SEAT_RAISE + 15, FLOOR_Z + SEAT_RAISE + 60)
    bx, bz = HIP[0] + CHEST_D / 2 + 5, FLOOR_Z + SEAT_RAISE + 60
    back = cq.Solid.makeBox(25, 2 * (HIP_HALF - 10), 600, cq.Vector(bx, -(HIP_HALF - 10), bz))
    back = back.rotate(cq.Vector(bx, 0, bz), cq.Vector(bx, 1, bz), RECLINE_DEG)
    seat = Part("seat + harness", cq.Compound.makeCompound([base, back]), 6.0, "#7f8c8d")
    return [driver, steer, pedal, seat]


# --- Cooling (hv-systems-options.md: ~2 kW to reject at a ~15 kW lapping average, est.) --------
# "scoop": an inlet behind the head restraint feeds a duct down the centre of the harness truss to a
# radiator laid over the motor (George asked for an F1-style roll-hoop scoop, 2026-12-06).
# "pod": the draft-2 radiator in the left side-pod flow (the pods are now full of modules).
COOLING = "scoop"
SCOOP_W = 170.0  # mouth width; the harness truss planes are at y = +-102..150, so <= ~190
SCOOP_Z = (975.0, 1080.0)  # mouth bottom/top: above the 6'2" helmet top (~974), under the main-hoop
#                            top tube (bottom ~1087) and under 1.1 m (T 8.2.1 limit behind the head
#                            restraint, if tech treats a cooling scoop as an aero device)
SCOOP_X = X_MH + 40.0  # mouth plane: clear of the helmet (back ~X_MH + 22) and the hoop tube
RAD_L, RAD_T, RAD_TILT = 300.0, 40.0, 35.0  # radiator core length along the slope, thickness, tilt (deg)
RAD_C = (X_MH + 210.0, 0.0, 590.0)  # radiator centre: over the motor (top ~440), inside the truss


def cooling_scoop() -> list[Part]:
    """Roll-hoop scoop + duct (composite shell, solid here for packaging) and the relocated radiator."""
    hw = SCOOP_W / 2
    z0, z1 = SCOOP_Z
    mouth = cq.Wire.makePolygon([cq.Vector(SCOOP_X, y, z) for y, z in ((-hw, z0), (hw, z0), (hw, z1), (-hw, z1))], close=True)
    # radiator: a slab sloping down toward the rear, its top face fed by the duct
    rad = box(RAD_C[0] - RAD_L / 2, RAD_C[0] + RAD_L / 2, -hw, hw, RAD_C[2] - RAD_T / 2, RAD_C[2] + RAD_T / 2)
    rad = rad.rotate(cq.Vector(*RAD_C), cq.Vector(RAD_C[0], 1, RAD_C[2]), RAD_TILT)
    a = math.radians(RAD_TILT)
    top = [cq.Vector(RAD_C[0] + u * math.cos(a) + (RAD_T / 2 + 5) * math.sin(a), y, RAD_C[2] - u * math.sin(a) + (RAD_T / 2 + 5) * math.cos(a))
           for u, y in ((-RAD_L / 2, -hw), (-RAD_L / 2, hw), (RAD_L / 2, hw), (RAD_L / 2, -hw))]
    # match the mouth's corner order: bottom-left, bottom-right, top-right, top-left -> rear-low edge is "bottom"
    face = cq.Wire.makePolygon([top[3], top[2], top[1], top[0]], close=True)
    duct = cq.Solid.makeLoft([mouth, face], True)
    return [
        Part("cooling scoop + duct (composite)", duct, 1.2, "#95a5a6"),
        Part("radiator + fan (scoop-fed)", rad, 4.0, "#3498db"),
    ]


def systems() -> list[Part]:
    """HV and support systems (hv-systems-options.md). Positions are packaging guesses."""
    mx = motor_x()
    parts = []
    # firewalls: behind the driver at the main hoop, and between the driver and each side pod
    walls = [box(X_MH + 15, X_MH + 18, -frame_y(X_MH), frame_y(X_MH), FLOOR_Z, 760)]
    if LAYOUT == "side_pods":
        for s in (1, -1):
            y = s * (FRAME_HIP_HALF - 5)
            walls.append(box(X_MH - 20 - MOD_L, X_MH - 20, min(y, y + s * 3), max(y, y + s * 3), FLOOR_Z, FLOOR_Z + 15 + MOD_W + 20))
    parts.append(Part("firewalls", cq.Compound.makeCompound(walls), 4.0, "#ecf0f1"))
    # HV box: contactors (EV200 x2), main fuse, IMD, BMS -- right side behind the hoop
    parts.append(Part("HV box (EV200s, fuse, IMD, Orion)", box(X_MH + 40, X_MH + 260, 165, 290, FLOOR_Z + 40, FLOOR_Z + 200), 6.0, "#c0392b"))
    if COOLING == "scoop":
        parts += cooling_scoop()
    else:
        # cooling: radiator in the left pod flow behind the hoop, pump below
        parts.append(Part("radiator + fan", box(X_MH + 60, X_MH + 340, 300, 340, FLOOR_Z + 60, FLOOR_Z + 240), 4.0, "#3498db"))
    parts.append(Part("coolant pump EBP40", cyl_x(X_MH + 140, -260, FLOOR_Z + 100, 35, 120), 1.2, "#3498db"))
    # LV: DC-DC and 12 V LiFePO4, low on the right behind the motor
    parts.append(Part("DC-DC + 12 V battery", box(BRACE_X + 40, BRACE_X + 160, 160, 215, FLOOR_Z + 60, FLOOR_Z + 200), 3.5, "#27ae60"))
    return parts


# --- Aero (aero-options.md; FS Rules 2026 T 8) ------------------------------
AERO = "floor"  # "floor" = bodywork + undertray + diffuser; "full" adds front and rear wings
RIDE_H = 40.0  # undertray height above ground (FS T 2.1: >= 30 mm)


def wing(x_le: float, chord: float, span: float, z: float, aoa: float, thick: float = 0.12) -> cq.Shape:
    """Cambered wing element along y: a thin airfoil-like section extruded over the span."""
    pts = [(0, 0), (0.3 * chord, thick * chord * 0.9), (chord, 0.02 * chord), (0.3 * chord, -0.25 * thick * chord)]
    prof = cq.Workplane("XZ").spline(pts[:3], includeCurrent=False).spline([pts[3], pts[0]], includeCurrent=True).close()
    solid = prof.extrude(span / 2, both=True).val()
    solid = solid.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), aoa)
    return solid.translate(cq.Vector(x_le, 0, z))


def aero() -> list[Part]:
    parts = []
    tire_front = -WHEEL_R
    tire_rear = WHEELBASE + WHEEL_R
    # nose cone: loft from the bulkhead box to a rounded tip ahead of it
    nose = (
        cq.Workplane("YZ", origin=(X_BH - TUBE_D, 0, 0))
        .center(0, 220)
        .rect(360, 340)
        .workplane(offset=-260)
        .center(0, -40)
        .ellipse(90, 70)
        .loft()
        .val()
    )
    # side pods: fairings over the battery modules, open at the front for the radiator duct
    pods = []
    w_out = frame_y(X_MH) + 40
    for s in (1, -1):
        y0, y1 = sorted((s * (FRAME_HIP_HALF - 10), s * w_out))
        outer = box(X_FH + 40, X_MH + 20, y0, y1, RIDE_H + 10, FLOOR_Z + MOD_W + 60)
        pods.append(outer.cut(box(X_FH + 37, X_MH + 17, y0 + 3, y1 - 3, RIDE_H + 13, FLOOR_Z + MOD_W + 57)))
    body = cq.Compound.makeCompound([nose] + pods)
    parts.append(Part("bodywork (nose, side pods)", body, 7.0, "#dfe6e9"))
    # undertray: flat floor between the wheels, then diffuser tunnels rising behind the side pods
    floor_w = TRACK_R / 2 - TIRE_W / 2 - 20
    floor = box(X_BH + 150, BRACE_X, -floor_w, floor_w, RIDE_H, RIDE_H + 4)
    tunnels = []
    x0, x1 = BRACE_X, tire_rear + 150  # flat floor under the rear bay; diffuser from the brace station
    for s in (1, -1):
        ya, yb = sorted((s * 230, s * floor_w))
        # ramp: thin plate rising ~12 deg from the floor to the rear
        rise = (x1 - x0) * math.tan(math.radians(12))
        ramp = box(0, (x1 - x0) / math.cos(math.radians(12)), ya, yb, 0, 4)
        ramp = ramp.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), -12).translate(cq.Vector(x0, 0, RIDE_H))
        tunnels.append(ramp)
        for yy in (ya, yb):  # strakes (side walls of the tunnel)
            tunnels.append(box(x0, x1, yy - 2, yy + 2, RIDE_H, RIDE_H + rise))
    parts.append(Part("undertray + diffuser", cq.Compound.makeCompound([floor] + tunnels), 7.0, "#636e72"))
    if AERO == "full":
        # front wing: two elements under 250 mm, within 700 mm of the tire fronts
        span_f = TRACK_F + TIRE_W - 40
        fw = [wing(tire_front - 600, 300, span_f, 70, -4), wing(tire_front - 330, 180, span_f - 300, 130, -18)]
        ends = [box(tire_front - 610, tire_front - 140, s * span_f / 2 - 4, s * span_f / 2 + 4, 40, 240) for s in (1, -1)]
        parts.append(Part("front wing (optional)", cq.Compound.makeCompound(fw + ends), 5.0, "#00b894"))
        # rear wing: inboard of the rear tires above 500 mm, top <= 1.1 m, TE <= 250 mm behind tires
        span_r = TRACK_R - TIRE_W - 40
        rw = [wing(tire_rear - 350, 380, span_r, 820, -6), wing(tire_rear - 20, 220, span_r, 930, -28)]
        ends = [box(tire_rear - 360, tire_rear + 240, s * span_r / 2 - 4, s * span_r / 2 + 4, 760, 1095) for s in (1, -1)]
        posts = [tube((WHEELBASE + 120, s * 220, 480), (tire_rear - 150, s * 220, 830), 30) for s in (1, -1)]
        parts.append(Part("rear wing (optional)", cq.Compound.makeCompound(rw + ends + posts), 7.0, "#00b894"))
    return parts


# --- Bolt-on closed-wheel body (track days that bar open-wheel cars) ----------------------------
# George, 2026-12-06: keep the car open-wheel for autocross (FS/FSAE require it) and design a
# bolt-on body that covers the wheels for track days. BODY = "closed" adds it.
BODY = "open"
FENDER_GAP = 45.0  # tire to fender, radial (covers ~30 mm bump plus tire growth)
FENDER_SIDE_GAP = 30.0  # outer tire face to the fender's outer wall
STEER_LOCK = 25.0  # deg, front tire sweep the fender must clear (rack travel +-30 mm, est.)
SKIN_KG_M2 = 2.5  # ~2 mm fibreglass (est.); carbon roughly halves it
SKIN_T = 3.0


def fender(x: float, s: int, front: bool) -> tuple[cq.Shape, float]:
    """Arch over the top half of the tire plus an outer wall down to the floor, so the wheel is
    covered in plan and side view. Returns the shell and its skin area (m^2)."""
    yc = s * (TRACK_F if front else TRACK_R) / 2
    sweep = WHEEL_R * math.sin(math.radians(STEER_LOCK)) if front else 0.0
    y_in = max(abs(yc) - TIRE_W / 2 - sweep - 10, 432.0)  # stop short of the front-box upper rail (y ~416)
    y_out = abs(yc) + TIRE_W / 2 + FENDER_SIDE_GAP
    r = WHEEL_R + FENDER_GAP + (sweep * 0.5 if front else 0.0)  # the tire's corners swing forward/back at lock
    width = y_out - y_in
    ya = s * y_in if s > 0 else s * y_out  # cylinder start (cq.Solid.makeCylinder runs along +y)
    arch = cq.Solid.makeCylinder(r + SKIN_T, width, cq.Vector(x, ya, WHEEL_R), cq.Vector(0, 1, 0)).cut(
        cq.Solid.makeCylinder(r, width, cq.Vector(x, ya, WHEEL_R), cq.Vector(0, 1, 0)))
    arch = arch.cut(box(x - r - 10, x + r + 10, ya - 1, ya + width + 1, -500, WHEEL_R))  # top half only
    wall_y = s * y_out
    wall = cq.Solid.makeCylinder(r + SKIN_T, SKIN_T, cq.Vector(x, wall_y - (SKIN_T if s > 0 else 0), WHEEL_R), cq.Vector(0, 1, 0))
    wall = wall.cut(box(x - r - 10, x + r + 10, wall_y - 10, wall_y + 10, -500, RIDE_H + 20))
    area = math.pi * r * width / 1e6 + (math.pi * r * r / 2 + 2 * r * (WHEEL_R - RIDE_H - 20)) / 1e6
    return arch.fuse(wall), area


def closed_body() -> list[Part]:
    shells, area = [], 0.0
    for x, front in ((0.0, True), (WHEELBASE, False)):
        for s in (1, -1):
            sh, a = fender(x, s, front)
            shells.append(sh)
            area += a
    # panels joining the fenders to the nose and side pods (top deck between front fender and pod,
    # and between pod and rear fender); approximated as flat skins at side-pod height
    joins = 0.0
    for s in (1, -1):
        yi, yo = sorted((s * (frame_y(X_FH) + 40), s * (TRACK_F / 2 - TIRE_W / 2)))
        shells.append(box(WHEEL_R + FENDER_GAP, X_FH + 40, yi, yo, 420, 420 + SKIN_T))
        joins += (X_FH + 40 - WHEEL_R - FENDER_GAP) * abs(yo - yi) / 1e6
        yi, yo = sorted((s * (frame_y(X_MH) + 40), s * (TRACK_R / 2 - TIRE_W / 2)))
        shells.append(box(X_MH + 20, WHEELBASE - WHEEL_R - FENDER_GAP, yi, yo, 420, 420 + SKIN_T))
        joins += (WHEELBASE - WHEEL_R - FENDER_GAP - X_MH - 20) * abs(yo - yi) / 1e6
    mass = (area + joins) * SKIN_KG_M2 * 1.25  # +25% for mounts, stays, fasteners, quick-release
    return [Part(f"bolt-on closed-wheel body ({area + joins:.1f} m2, track days)", cq.Compound.makeCompound(shells), round(mass, 1), "#b2bec3")]


def mass_props(parts: list[Part]) -> dict:
    total = sum(p.mass for p in parts)
    cx = sum(p.mass * p.solid.Center().x for p in parts) / total
    cz = sum(p.mass * p.solid.Center().z for p in parts) / total
    rear = cx / WHEELBASE
    return {"total_kg": total, "cg_x": cx, "cg_z": cz, "front_pct": 100 * (1 - rear), "rear_pct": 100 * rear}


def build() -> list[Part]:
    fr, fr_mass = frame()
    parts = [Part("frame (FEA-sized, 1in tube)", fr, fr_mass, "#e67e22")]
    parts += battery() + drivetrain() + corners() + driver_and_controls() + systems() + aero()
    if BODY == "closed":
        parts += closed_body()
    # Not modelled but counted: HV/LV wiring, brake lines, coolant, body panels, fasteners
    parts.append(Part("misc (wiring, lines, coolant, fasteners)", cq.Solid.makeSphere(1, cq.Vector(X_MH, 0, 250)), 10.0, "#ffffff"))
    return parts


def render(parts: list[Part], path: Path, x_range: tuple[float, float] = (-950, 2350), heading: str | None = None) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    views = [("Iso (rear left)", 22, -125), ("Iso (front right)", 18, 40), ("Side", 0, -90), ("Top", 90, -90)]
    fig = plt.figure(figsize=(16, 13))
    for i, (title, elev, azim) in enumerate(views):
        ax = fig.add_subplot(2, 2, i + 1, projection="3d")
        for p in parts:
            if p.name.startswith("misc"):
                continue
            verts, tris = p.solid.tessellate(1.5, 0.4)
            pts = [(v.x, v.y, v.z) for v in verts]
            ax.add_collection3d(
                Poly3DCollection([[pts[a], pts[b], pts[c]] for a, b, c in tris], facecolor=p.color, edgecolor="none", alpha=0.92)
            )
        span = x_range[1] - x_range[0]
        ax.set_xlim(*x_range)
        ax.set_ylim(-span / 2, span / 2)
        ax.set_zlim(0, span / 2)
        ax.set_box_aspect((span, span, span / 2), zoom=1.45)
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title)
        ax.set_axis_off()
    from matplotlib.patches import Patch

    seen = {}
    for p in parts:
        if not p.name.startswith("misc"):
            label = p.name.split(" L")[0].split(" R")[0].replace("front ", "").replace("rear ", "")
            label = "battery modules" if label.startswith("module") else label
            seen.setdefault(p.color, label)
    fig.legend(handles=[Patch(color=c, label=l) for c, l in seen.items()], loc="lower center", ncol=5, fontsize=9, frameon=False)
    fig.suptitle(heading or f"07-011 proto chassis, draft 2 ({LAYOUT}, aero: {AERO}); 6'2\" driver envelope shown", fontsize=13)
    fig.tight_layout(rect=(0, 0.06, 1, 0.97))
    fig.savefig(path, dpi=110)


def run(layout: str, aero_mode: str = "floor", body: str = "open") -> None:
    global LAYOUT, AERO, BODY
    LAYOUT, AERO, BODY = layout, aero_mode, body
    tag = f"{layout}-{aero_mode}" + ("-closed" if body == "closed" else "")
    parts = build()
    asm = cq.Assembly(name=f"proto-chassis-{tag}")
    for i, p in enumerate(parts):
        if p.name.startswith("misc"):
            continue
        asm.add(p.solid, name=f"{i:02d} {p.name}", color=cq.Color(p.color))
    asm.save(str(OUT / f"proto-chassis-{tag}.step"))
    solids = cq.Compound.makeCompound([p.solid for p in parts if not p.name.startswith("misc")])
    cq.exporters.export(solids, str(OUT / f"proto-chassis-{tag}.stl"), tolerance=1.0)
    render(parts, OUT / f"proto-chassis-{tag}.png")

    mp = mass_props(parts)
    car = mass_props([p for p in parts if not p.name.startswith("driver")])
    bb = solids.BoundingBox()
    print(f"\n== {tag} ==")
    print(f"with driver:    {mp['total_kg']:.0f} kg, F/R {mp['front_pct']:.0f}/{mp['rear_pct']:.0f}, CG height {mp['cg_z']:.0f} mm")
    print(f"without driver: {car['total_kg']:.0f} kg, F/R {car['front_pct']:.0f}/{car['rear_pct']:.0f}, CG height {car['cg_z']:.0f} mm")
    print(f"overall: L {bb.xlen:.0f} x W {bb.ylen:.0f} x H {bb.zlen:.0f} mm")
    n = nodes()
    print(f"cockpit frame half-width at main hoop: {n['mh_lo'][1]:.0f} mm")
    (bx, _, bz), (fx, _, fz) = n["mh_br"], n["rbr"]
    ang = math.degrees(math.atan2(fx - bx, bz - fz))
    print(f"main hoop top z={n['mh_top'][2]:.0f}; brace {math.dist(n['mh_br'], n['rbr']):.0f} mm long at {ang:.0f} deg to the hoop (FS >= 30)")
    fit_check(n)


def fit_check(n: dict) -> None:
    """Helmet clearance to the line joining the front- and main-hoop tops (FSAE asks >= 50 mm)
    and pedal room, for each end of the driver range."""
    (x1, _, z1), (x2, _, z2) = n["fh_top"], n["mh_top"]
    feet = {}
    for key in DRIVERS:
        set_driver(key)
        hc = head_center()
        line_z = z1 + (z2 - z1) * (hc.x - x1) / (x2 - x1)
        feet[key] = feet_x()
        print(
            f"  {key:22s} helmet clearance {line_z - hc.z - HELMET_R:4.0f} mm to hoop line,"
            f" {z2 - hc.z - HELMET_R:4.0f} mm below main hoop top;"
            f" feet {feet[key] - X_BH:4.0f} mm short of bulkhead"
        )
    print(f"  pedal-box (or seat) adjustment needed: {max(feet.values()) - min(feet.values()):.0f} mm")
    set_driver("large (6'2\", 220 lb)")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    print(f"{'part':38s} {'kg':>6s}")
    for p in build():
        print(f"{p.name:38s} {p.mass:6.1f}")
    # Draft 2: side pods chosen (balance); aero runs with the floor only and with optional wings
    for aero_mode in ("floor", "full"):
        run("side_pods", aero_mode)
    run("side_pods", "floor", "closed")  # bolt-on closed-wheel body for track days


if __name__ == "__main__":
    main()
