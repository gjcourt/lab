"""Packaging prototype of the 07-011 rolling chassis (draft 0).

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
WHEELBASE = 1700.0  # R3: 1650-1750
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
TUBE_D = 25.4  # 1.0 in placeholder; FSAE minimums vary by member
FLOOR_Z = 60.0  # frame bottom rail height (ground clearance placeholder)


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
X_BH, X_FH, X_MH, X_RB = -380.0, 420.0, 1060.0, 1900.0
NODES = {
    # front bulkhead
    "bh_lo": (X_BH, 160, FLOOR_Z),
    "bh_hi": (X_BH, 160, 380),
    # front hoop
    "fh_lo": (X_FH, 300, FLOOR_Z),
    "fh_mid": (X_FH, 300, 330),
    "fh_top": (X_FH, 220, 640),
    # main hoop
    "mh_lo": (X_MH, 380, FLOOR_Z),
    "mh_mid": (X_MH, 380, 330),
    "mh_top": (X_MH, 260, 1140),
    # rear frame (around battery and motor)
    "rb_lo": (X_RB, 330, FLOOR_Z + 60),
    "rb_hi": (X_RB, 330, 480),
    "ra_lo": (WHEELBASE, 380, FLOOR_Z + 40),
    "ra_hi": (WHEELBASE, 380, 480),
}
MEMBERS = [
    ("bh_lo", "bh_hi"),
    ("bh_lo", "fh_lo"),
    ("bh_hi", "fh_mid"),
    ("bh_hi", "fh_top"),
    ("bh_lo", "fh_mid"),  # bulkhead support diagonal
    ("fh_lo", "fh_mid"),
    ("fh_mid", "fh_top"),
    ("fh_lo", "mh_lo"),  # lower side rail
    ("fh_mid", "mh_mid"),  # side impact upper
    ("fh_lo", "mh_mid"),  # side impact diagonal
    ("fh_top", "mh_top"),  # top rail (placeholder; real cars use hoop braces)
    ("mh_lo", "mh_mid"),
    ("mh_mid", "mh_top"),
    ("mh_top", "rb_hi"),  # main hoop brace
    ("mh_lo", "ra_lo"),
    ("mh_mid", "ra_hi"),
    ("ra_lo", "ra_hi"),
    ("ra_lo", "rb_lo"),
    ("ra_hi", "rb_hi"),
    ("rb_lo", "rb_hi"),
    ("mh_lo", "ra_hi"),  # rear diagonal
]
CROSS = ["bh_lo", "bh_hi", "fh_lo", "fh_top", "mh_lo", "mh_top", "ra_lo", "ra_hi", "rb_lo", "rb_hi"]


def nodes() -> dict:
    n = dict(NODES)
    if LAYOUT == "side_pods":
        # widen the cockpit so two edge-on modules fit each side of the driver
        w = FRAME_HIP_HALF + 2 * MOD_T + 6 + TUBE_D / 2 + 15
        for k in ("fh_lo", "fh_mid", "mh_lo", "mh_mid"):
            x, _, z = n[k]
            n[k] = (x, w, z)
    return n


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
    # 1.0 x 0.065 in steel ~ 0.95 kg/m; nodes/gussets/brackets +25%
    mass = length / 1000 * 0.95 * 1.25
    return cq.Compound.makeCompound(tubes), mass


def battery() -> list[Part]:
    """rear_stack: flat, stacked 4 high across the car behind the main hoop.
    side_pods: standing on their long edge, two each side of the driver."""
    parts = []
    if LAYOUT == "side_pods":
        x1 = X_MH - 20
        x0 = x1 - MOD_L
        z0 = FLOOR_Z + 15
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


def drivetrain() -> list[Part]:
    bat_x1 = X_MH + 40 + (MOD_W if LAYOUT == "rear_stack" else 0)
    motor_x = bat_x1 + 30 + MOTOR_D / 2
    motor = Part("motor ME1616", cyl_y(motor_x, 0, 300, MOTOR_D / 2, MOTOR_L), MOTOR_MASS, "#2c3e50")
    diff = Part("diff + sprocket", cyl_y(WHEELBASE, 0, WHEEL_R, 90, 160), 8.0, "#7f8c8d")
    cx, cy, cz = CTRL_DIMS
    bat_top = FLOOR_Z + 20 + N_MOD * (MOD_T + 6) if LAYOUT == "rear_stack" else 330
    ctrl = Part(
        "controller Sevcon Gen4 S6",
        box(X_MH + 60, X_MH + 60 + cx, -cy / 2, cy / 2, bat_top + 10, bat_top + 10 + cz),
        CTRL_MASS,
        "#8e44ad",
    )
    shafts = Part(
        "halfshafts",
        cq.Compound.makeCompound(
            [tube((WHEELBASE, s * 80, WHEEL_R), (WHEELBASE, s * (TRACK_R / 2 - 60), WHEEL_R), 30) for s in (1, -1)]
        ),
        6.0,
        "#7f8c8d",
    )
    return [motor, diff, ctrl, shafts]


def corners() -> list[Part]:
    parts = []
    for x, track, tag in ((0.0, TRACK_F, "front"), (WHEELBASE, TRACK_R, "rear")):
        for s in (1, -1):
            yc = s * track / 2
            parts.append(Part(f"{tag} wheel", cyl_y(x, yc, WHEEL_R, WHEEL_R, TIRE_W), 9.0, "#1b1b1b"))
            # upright + hub + brake (placeholder mass)
            parts.append(Part(f"{tag} upright", box(x - 40, x + 40, yc - s * 120 - 20, yc - s * 120 + 20, 120, 400), 4.0, "#95a5a6"))
            # wishbones: from frame pickups to upright
            y_in = s * NODES["bh_lo"][1] if tag == "front" else s * NODES["ra_lo"][1]
            arms = []
            for z_in, z_out in ((FLOOR_Z + 40, 150), (330, 370)):
                for dx in (-160, 160):
                    arms.append(tube((x + dx, y_in, z_in), (x, yc - s * 120, z_out), 19))
            parts.append(Part(f"{tag} wishbones", cq.Compound.makeCompound(arms), 3.0, "#bdc3c7"))
    return parts


TORSO_DIR = cq.Vector(0.25, 0, 1).normalized()  # ~14 deg recline
HIP = (X_MH - 180, 0, FLOOR_Z + 120)


def set_driver(key: str) -> None:
    global STATURE, DRIVER_MASS, HIP_HALF
    STATURE, DRIVER_MASS, HIP_HALF = DRIVERS[key]


def seated_height() -> float:
    return SEATED_FRAC * STATURE


def leg_len() -> float:
    return LEG_FRAC * STATURE


def head_center() -> cq.Vector:
    return cq.Vector(*HIP) + TORSO_DIR * (seated_height() - 2 * HELMET_R + 40)


def driver_and_controls() -> list[Part]:
    # Seated envelope from STATURE (D6): hips at the main-hoop side, legs toward the bulkhead.
    torso = cq.Solid.makeCylinder(HIP_HALF - 15, seated_height() - 2 * HELMET_R, cq.Vector(*HIP), TORSO_DIR)
    head = cq.Solid.makeSphere(HELMET_R, head_center(), angleDegrees1=-90, angleDegrees2=90)
    legs = cq.Solid.makeCylinder(110, leg_len(), cq.Vector(*HIP), cq.Vector(-1, 0, 0.18).normalized())
    driver = Part("driver envelope (derived)", cq.Compound.makeCompound([torso, head, legs]), DRIVER_MASS, "#2980b9")
    wheel = Part(
        "steering wheel",
        cq.Solid.makeCylinder(130, 25, cq.Vector(X_FH + 140, 0, 520), cq.Vector(1, 0, 0.3).normalized()),
        2.0,
        "#34495e",
    )
    return [driver, wheel]


def mass_props(parts: list[Part]) -> dict:
    total = sum(p.mass for p in parts)
    cx = sum(p.mass * p.solid.Center().x for p in parts) / total
    cz = sum(p.mass * p.solid.Center().z for p in parts) / total
    rear = cx / WHEELBASE
    return {"total_kg": total, "cg_x": cx, "cg_z": cz, "front_pct": 100 * (1 - rear), "rear_pct": 100 * rear}


def build() -> list[Part]:
    fr, fr_mass = frame()
    parts = [Part("frame (placeholder tubes)", fr, fr_mass, "#e67e22")]
    parts += battery() + drivetrain() + corners() + driver_and_controls()
    # Not modelled but counted: BMS, HV/LV wiring, brakes lines, seat, body
    parts.append(Part("misc (BMS, wiring, seat, brakes)", cq.Solid.makeSphere(1, cq.Vector(X_MH, 0, 250)), 20.0, "#ffffff"))
    return parts


def render(parts: list[Part], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    views = [("Iso", 22, -125), ("Side", 0, -90), ("Top", 90, -90)]
    fig = plt.figure(figsize=(18, 6.5))
    for i, (title, elev, azim) in enumerate(views):
        ax = fig.add_subplot(1, 3, i + 1, projection="3d")
        for p in parts:
            if p.name.startswith("misc"):
                continue
            verts, tris = p.solid.tessellate(2.0, 0.5)
            pts = [(v.x, v.y, v.z) for v in verts]
            ax.add_collection3d(
                Poly3DCollection([[pts[a], pts[b], pts[c]] for a, b, c in tris], facecolor=p.color, edgecolor="none", alpha=0.9)
            )
        ax.set_xlim(-450, 2000)
        ax.set_ylim(-1225, 1225)
        ax.set_zlim(0, 1225)
        ax.set_box_aspect((2450, 2450, 1225))
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title)
        ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def run(layout: str) -> None:
    global LAYOUT
    LAYOUT = layout
    parts = build()
    asm = cq.Assembly(name=f"proto-chassis-{layout}")
    for i, p in enumerate(parts):
        if p.name.startswith("misc"):
            continue
        asm.add(p.solid, name=f"{i:02d} {p.name}", color=cq.Color(p.color))
    asm.save(str(OUT / f"proto-chassis-{layout}.step"))
    solids = cq.Compound.makeCompound([p.solid for p in parts if not p.name.startswith("misc")])
    cq.exporters.export(solids, str(OUT / f"proto-chassis-{layout}.stl"), tolerance=1.0)
    render(parts, OUT / f"proto-chassis-{layout}.png")

    mp = mass_props(parts)
    car = mass_props([p for p in parts if not p.name.startswith("driver")])
    bb = solids.BoundingBox()
    print(f"\n== {layout} ==")
    print(f"with driver:    {mp['total_kg']:.0f} kg, F/R {mp['front_pct']:.0f}/{mp['rear_pct']:.0f}, CG height {mp['cg_z']:.0f} mm")
    print(f"without driver: {car['total_kg']:.0f} kg, F/R {car['front_pct']:.0f}/{car['rear_pct']:.0f}, CG height {car['cg_z']:.0f} mm")
    print(f"overall: L {bb.xlen:.0f} x W {bb.ylen:.0f} x H {bb.zlen:.0f} mm")
    n = nodes()
    print(f"cockpit frame half-width at main hoop: {n['mh_lo'][1]:.0f} mm")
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
        feet[key] = HIP[0] - leg_len() * 0.984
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
    for layout in LAYOUTS:
        run(layout)


if __name__ == "__main__":
    main()
