"""Two-seat road car: first-pass packaging (07-011, design-spec.md §1, R11-R15, D11, D12).

George, 2026-12-06: a road car with centred batteries, two adult seats side by side, his child in a
booster on the passenger seat once old enough. This is a **layout sketch**: where things go, how
wide and heavy the car gets, and where the CG lands. The frame is an outline (not FEA-sized) and
most masses are estimates (marked est.). The track-car model (chassis.py) supplies the helpers,
the occupant envelopes and the drivetrain parts.

Run: ~/.venvs/cadquery/bin/python road_layout.py   -> out/road-two-seat.png, .step
"""

from __future__ import annotations

import math

import cadquery as cq

import chassis as c

Part, box, tube, cyl_x, cyl_y = c.Part, c.box, c.tube, c.cyl_x, c.cyl_y

# --- Layout parameters (mm; x rearward from the front axle, y left, z up) -----------------------
# Side-by-side adults need ~1.1 m of width at their feet, but the front suspension needs a narrow
# frame at the axle. So, as in a Caterham/Lotus 7, the footwells sit BEHIND the front suspension:
# the cockpit moves rearward by SHIFT and a narrow nose box carries the front arms.
TRACK_F, TRACK_R = 1410.0, 1460.0  # rear: the tires' inner edges clear the wide cockpit at the main hoop
TIRE_OD, TIRE_W = 552.0, 185.0  # 185/60R13-class DOT road tire (est.); slicks are not road legal
WHEEL_R = TIRE_OD / 2
RIM_R = 165.0  # 13" rim, lowest rim point = WHEEL_R - RIM_R above ground
FLOOR_Z = 130.0  # frame floor rail centre; bottom ~117 mm, above the rim bottom (R14)
DZ = FLOOR_Z - c.FLOOR_Z  # occupants and seats move up with the floor (track car floor at 60)

TUNNEL_HALF = 95.0  # battery tunnel: 2 modules on edge side by side (2 x 79 + gaps + walls)
SEAT_Y = TUNNEL_HALF + 10 + c.FRAME_HIP_HALF + 10  # seat centre line, each side of the tunnel
COCKPIT_HALF = SEAT_Y + c.FRAME_HIP_HALF + 25  # inside of the side structure
SIDE_DEPTH = 60.0  # side-impact structure depth outboard of the cockpit (double rail)
FRAME_HALF = COCKPIT_HALF + SIDE_DEPTH
NOSE_HALF = 330.0  # front suspension box: arms from here to the wheels (track car had ~309-360)
FRONT_ARM_X = 160.0  # rear leg of the front wishbones; the footwell bulkhead must be behind it

c.set_driver("large (6'2\", 220 lb)")
PEDAL_FRONT = c.feet_x() - 170  # track-car pedal box front, before the shift
X_FW_MIN = max(FRONT_ARM_X + 60, WHEEL_R + 55)  # behind the arm pickups and behind the front tires
SHIFT = X_FW_MIN - (PEDAL_FRONT - 40)
X_FW = PEDAL_FRONT - 40 + SHIFT  # footwell bulkhead
X_FH, X_MH = c.X_FH + SHIFT, c.X_MH + SHIFT  # front hoop / windscreen frame, main hoop
X_NOSE = -600.0  # front crash structure ends here; bumper ahead of it
CHAIN_C = c.WHEELBASE - c.motor_x()  # motor-to-diff centre distance from the track car
# rear: diff 60 mm clear of the main hoop plus the 72T sprocket radius; motor BEHIND the axle
WHEELBASE = X_MH + 60 + c.SPROCKET_R / 2
X_RB = WHEELBASE + CHAIN_C + c.MOTOR_D / 2 + 60  # rear of the frame, behind the motor
FRONT_HALF, REAR_HALF = NOSE_HALF, 425.0
MH_HALF = COCKPIT_HALF + 15  # side structure tapers in at the main hoop so the rear tires clear it
FH_TOP_Z, MH_TOP_Z = 760.0 + DZ, c.MH_TOP_Z + DZ

TUBE_KG_M = 0.96  # track car: 50 kg of tube over ~52 m of frame (mixed sizes)
CRASH_ALLOWANCE_KG = 10.0  # front/rear crush structure and heavier side rails for road impacts (est., R15)


def frame() -> tuple[Part, float]:
    """Outline space frame: nose crash box, narrow front suspension box, footwell bulkhead, wide
    cockpit with side-impact rails, main hoop over both seats, front hoop / windscreen frame, rear
    box around the diff and motor. For packaging and a mass estimate only."""
    n = {
        "bh": (X_NOSE, 260), "fs": (-250, NOSE_HALF), "fa": (FRONT_ARM_X, NOSE_HALF), "fw": (X_FW, FRAME_HALF),
        "fh": (X_FH, FRAME_HALF), "mh": (X_MH, MH_HALF), "ra": (WHEELBASE - 70, REAR_HALF), "rb": (X_RB, 360),
    }
    lo = {k: FLOOR_Z for k in n}
    hi = {k: (480 + DZ if k in ("ra", "rb") else 400 + DZ) for k in n}
    order = list(n)
    tubes, length = [], 0.0

    def add(p, q):
        nonlocal length
        tubes.append(tube(p, q))
        length += math.dist(p, q)

    for s in (1, -1):
        P = lambda k, z: (n[k][0], s * n[k][1], z)  # noqa: E731
        for a, b in zip(order, order[1:]):
            add(P(a, lo[a]), P(b, lo[b]))  # lower rail
            add(P(a, hi[a]), P(b, hi[b]))  # upper rail
            add(P(a, lo[a]), P(b, hi[b]))  # side diagonal
        for k in order:
            add(P(k, lo[k]), P(k, hi[k]))  # verticals
        # side-impact: inner lower rail and a mid rail along the cockpit
        add((X_FW, s * COCKPIT_HALF, FLOOR_Z), (X_MH, s * COCKPIT_HALF, FLOOR_Z))
        add((X_FW, s * FRAME_HALF, FLOOR_Z + 170), (X_MH, s * MH_HALF, FLOOR_Z + 170))
        # hoops: front hoop doubles as the windscreen frame; main hoop spans both seats
        add((X_FH, s * FRAME_HALF, 400 + DZ), (X_FH + 40, s * (FRAME_HALF - 120), FH_TOP_Z))
        add((X_MH, s * MH_HALF, 400 + DZ), (X_MH, s * (FRAME_HALF - 140), MH_TOP_Z))
        add((X_MH, s * (FRAME_HALF - 140), MH_TOP_Z - 40), (X_MH + 420, s * REAR_HALF, 480 + DZ))  # hoop brace
        # tunnel rails (carry the battery modules)
        add((X_FW, s * TUNNEL_HALF, FLOOR_Z), (X_MH + 40, s * TUNNEL_HALF, FLOOR_Z))
        add((X_FW, s * TUNNEL_HALF, FLOOR_Z + 320), (X_MH + 40, s * TUNNEL_HALF, FLOOR_Z + 320))
    for k in order:  # cross members, floor and top
        add((n[k][0], n[k][1], lo[k]), (n[k][0], -n[k][1], lo[k]))
        add((n[k][0], n[k][1], hi[k]), (n[k][0], -n[k][1], hi[k]))
    add((X_FH + 40, FRAME_HALF - 120, FH_TOP_Z), (X_FH + 40, -(FRAME_HALF - 120), FH_TOP_Z))
    add((X_MH, FRAME_HALF - 140, MH_TOP_Z), (X_MH, -(FRAME_HALF - 140), MH_TOP_Z))
    for s in (1, -1):  # floor diagonals in each cockpit bay
        add((X_FW, s * FRAME_HALF, FLOOR_Z), (X_MH, -s * TUNNEL_HALF, FLOOR_Z))
    mass = length / 1000 * TUBE_KG_M * 1.25 + CRASH_ALLOWANCE_KG
    return Part(f"frame outline (est., {length / 1000:.0f} m of tube)", cq.Compound.makeCompound(tubes), round(mass, 1), "#e67e22"), length


def occupants() -> list[Part]:
    """The track car's driver envelope, seat and controls, moved up DZ and out to each seat."""
    c.LAYOUT = "side_pods"
    c.set_driver("large (6'2\", 220 lb)")
    base = {p.name: p for p in c.driver_and_controls()}
    out = []
    for y, who in ((SEAT_Y, "driver"), (-SEAT_Y, "passenger")):
        mv = cq.Vector(SHIFT, y, DZ)
        for name, p in base.items():
            if who == "passenger" and not (name.startswith("driver") or name.startswith("seat")):
                continue  # steering and pedals on the driver's side only
            label = name.replace("driver envelope (derived)", f"{who} envelope (6'2\", est.)").replace("seat + harness", f"{who} seat + 3-point belt")
            out.append(Part(label, p.solid.translate(mv), p.mass, p.color))
    return out


def battery() -> list[Part]:
    """Four modules standing on their long edge in the tunnel: two side by side, two in a row."""
    L, W, T = c.MOD_L, c.MOD_W, c.MOD_T
    x0 = X_FW + 20  # tunnel runs from the footwell bulkhead, between the occupants' legs
    parts = []
    for i, x in enumerate((x0, x0 + L + 10)):
        for j, y0 in enumerate((-T - 3, 3)):
            parts.append(Part(f"module {2 * i + j + 1}", box(x, x + L, y0, y0 + T, FLOOR_Z + 15, FLOOR_Z + 15 + W), c.MOD_MASS, "#c0392b"))
    return parts


def wheels() -> list[Part]:
    parts = []
    for x, tr, tag in ((0.0, TRACK_F, "front"), (WHEELBASE, TRACK_R, "rear")):
        for s in (1, -1):
            yc = s * tr / 2
            tire = cyl_y(x, yc, WHEEL_R, WHEEL_R, TIRE_W).cut(cyl_y(x, yc, WHEEL_R, RIM_R, TIRE_W + 2))
            parts.append(Part(f"{tag} tire 185/60R13 (est.)", tire, 6.5, "#1e1e1e"))
            parts.append(Part(f"{tag} wheel 13x6 (est.)", cyl_y(x, yc, WHEEL_R, RIM_R, TIRE_W - 20), 4.5, "#b2bec3"))
            parts.append(Part(f"{tag} upright, hub, brake, links, damper (est.)", box(x - 40, x + 40, yc - s * 140 - 20, yc - s * 140 + 20, WHEEL_R - 120, WHEEL_R + 120), 9.0, "#7f8c8d"))
            # cycle fender: arch over the top of the tire, as wide as the tread (VC 27600)
            r = WHEEL_R + 40
            arch = cyl_y(x, yc, WHEEL_R, r + 3, TIRE_W + 30).cut(cyl_y(x, yc, WHEEL_R, r, TIRE_W + 32))
            arch = arch.cut(box(x - r - 10, x + r + 10, yc - 200, yc + 200, -10, WHEEL_R + 60))
            parts.append(Part(f"{tag} cycle fender (est.)", arch, 1.5, "#dfe6e9"))
    return parts


def drivetrain() -> list[Part]:
    """Track-car motor, diff, chain, halfshafts and controller, mirrored so the motor sits behind
    the rear axle, then moved to the new axle and up with the floor. Halfshafts are redrawn for the
    wider rear track."""
    keep = ("motor", "diff", "#520", "controller")
    out = []
    for p in c.drivetrain():
        if p.name.startswith(keep):
            sol = p.solid.mirror("YZ", cq.Vector(c.WHEELBASE, 0, 0)).translate(cq.Vector(WHEELBASE - c.WHEELBASE, 0, DZ))
            out.append(Part(p.name + (" (behind the axle)" if p.name.startswith("motor") else ""), sol, p.mass, p.color))
    hub_y = TRACK_R / 2 - 110
    shafts = [tube((WHEELBASE, s * 75, c.DIFF_Z + DZ), (WHEELBASE, s * hub_y, WHEEL_R), 28) for s in (1, -1)]
    out.append(Part("halfshafts + tripods", cq.Compound.makeCompound(shafts), 7.5, "#95a5a6"))
    return out


def road_equipment() -> list[Part]:
    """R11 items. Masses are estimates."""
    w = FRAME_HALF - 120
    screen = box(X_FH - 160, X_FH - 154, -w, w, 400 + DZ, FH_TOP_Z - 20)
    screen = screen.rotate(cq.Vector(X_FH - 157, 0, 400 + DZ), cq.Vector(X_FH - 157, 1, 400 + DZ), 25)
    bumpers = [tube((X_NOSE - 140, -560, 260), (X_NOSE - 140, 560, 260), 50), tube((X_RB + 160, -620, 330), (X_RB + 160, 620, 330), 50)]
    bumpers += [tube((X_NOSE - 140, s * 240, 260), (X_NOSE - 15, s * 240, 260), 40) for s in (1, -1)]  # crush cans
    bumpers += [tube((X_RB + 160, s * 330, 330), (X_RB, s * 330, 330), 40) for s in (1, -1)]
    lamps = [cyl_x(X_NOSE + 100, s * 520, 420, 70, 60) for s in (1, -1)] + [box(X_RB + 150, X_RB + 175, s * 560 - 60, s * 560 + 60, 380, 440) for s in (1, -1)]
    mirrors = [box(X_FH + 60, X_FH + 80, *sorted((s * (FRAME_HALF + 40), s * (FRAME_HALF + 160))), 640, 720) for s in (1, -1)]
    return [
        Part("windscreen + wiper (est.)", screen, 6.0, "#74b9ff"),
        Part("bumpers + crush cans (est.)", cq.Compound.makeCompound(bumpers), 8.0, "#636e72"),
        Part("lights, horn, mirrors, wiring (est.)", cq.Compound.makeCompound(lamps + mirrors), 6.0, "#fdcb6e"),
    ]


def systems() -> list[Part]:
    """HV box and charger in the nose box ahead of the footwells, radiator at the nose, LV at the
    rear. Positions are packaging guesses."""
    return [
        Part("HV box (contactors, fuse, IMD, BMS)", box(-230, -10, -150, 150, FLOOR_Z + 210, FLOOR_Z + 330), 6.0, "#c0392b"),
        Part("charger 6.6 kW + J1772 inlet (est.)", box(X_FW - 230, X_FW - 20, -150, 150, FLOOR_Z + 210, FLOOR_Z + 320), 8.0, "#e17055"),
        Part("radiator + fan, nose-mounted (est.)", box(X_NOSE + 10, X_NOSE + 50, -220, 220, 180, 420), 5.0, "#3498db"),
        Part("coolant pump + lines (est.)", cyl_x(X_NOSE + 120, 0, 220, 35, 120), 3.0, "#3498db"),
        Part("DC-DC + 12 V battery", box(WHEELBASE + 120, WHEELBASE + 240, 160, 215, FLOOR_Z + 220, FLOOR_Z + 360), 3.5, "#27ae60"),
        Part("body: floor pan, tunnel cover, side skins, nose (est.)", box(X_NOSE, X_RB, -5, 5, FLOOR_Z - 15, FLOOR_Z - 12), 18.0, "#dfe6e9"),
        Part("misc (HV/LV wiring, lines, fasteners) (est.)", cq.Solid.makeSphere(1, cq.Vector(X_MH, 0, 300)), 12.0, "#ffffff"),
    ]


def build() -> list[Part]:
    fr, _ = frame()
    return [fr] + battery() + occupants() + wheels() + drivetrain() + road_equipment() + systems()


def clashes(parts: list[Part]) -> list[str]:
    out = []
    skip = ("misc", "body")
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            if a.name.startswith(skip) or b.name.startswith(skip):
                continue
            try:
                v = a.solid.intersect(b.solid).Volume()
            except Exception:
                continue
            if v > 500:
                out.append(f"{a.name} x {b.name}: {v / 1000:.1f} cm3")
    return out


def main() -> None:
    c.OUT.mkdir(exist_ok=True)
    parts = build()
    print(f"{'part':58s} {'kg':>6s}")
    for p in parts:
        print(f"{p.name:58s} {p.mass:6.1f}")
    car = [p for p in parts if "envelope" not in p.name]
    with_driver = [p for p in parts if "passenger envelope" not in p.name]

    def props(ps):
        tot = sum(p.mass for p in ps)
        cx = sum(p.mass * p.solid.Center().x for p in ps) / tot
        cz = sum(p.mass * p.solid.Center().z for p in ps) / tot
        cy = sum(p.mass * p.solid.Center().y for p in ps) / tot
        return tot, 100 * (1 - cx / WHEELBASE), cz, cy

    for label, ps in (("car (no occupants)", car), ("with driver", with_driver), ("with driver + adult passenger", parts)):
        tot, front, cz, cy = props(ps)
        print(f"{label:32s} {tot:5.0f} kg  F/R {front:.0f}/{100 - front:.0f}  CG z {cz:.0f} mm  CG y {cy:+.0f} mm")
    bb = cq.Compound.makeCompound([p.solid for p in parts if not p.name.startswith("misc")]).BoundingBox()
    print(f"overall: L {bb.xlen:.0f} x W {bb.ylen:.0f} x H {bb.zlen:.0f} mm; frame {2 * FRAME_HALF:.0f} mm wide at the cockpit")
    print(f"wheelbase {WHEELBASE:.0f} mm; cockpit moved back {SHIFT:.0f} mm; footwell bulkhead x {X_FW:.0f}; tracks {TRACK_F:.0f}/{TRACK_R:.0f}")
    print(f"seat centres y = +-{SEAT_Y:.0f} mm; tunnel {2 * TUNNEL_HALF:.0f} mm wide; floor bottom {FLOOR_Z - 12.7:.0f} mm, rim bottom {WHEEL_R - RIM_R:.0f} mm")
    cl = clashes(parts)
    print("clashes:" if cl else "clashes: none")
    for line in cl:
        print("  " + line)
    c.render(parts, c.OUT / "road-two-seat.png", x_range=(-1000, 3100),
             heading="07-011 two-seat road car, packaging first pass; 6'2\" occupants shown")
    asm = cq.Assembly(name="road-two-seat")
    for i, p in enumerate(parts):
        if not p.name.startswith("misc"):
            asm.add(p.solid, name=f"{i:02d} {p.name}", color=cq.Color(p.color))
    asm.save(str(c.OUT / "road-two-seat.step"))


if __name__ == "__main__":
    main()
