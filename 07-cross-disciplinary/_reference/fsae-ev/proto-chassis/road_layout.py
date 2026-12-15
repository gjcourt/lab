"""Two-seat road car: packaging, draft 2 (07-011, design-spec.md §1, R11-R15, D11-D13).

George, 2026-12-06: a road car with centred batteries, two adult seats side by side (his child in a
booster once old enough), upright seating "like the evija or vantage", body "between an Aston
Martin and a lotus", and "about that size". This is a **layout sketch**: where things go, how big
and heavy the car gets, and where the CG lands. The frame is an outline (not FEA-sized), the body
is drawn as its outline only, and most masses are estimates (marked est.).

Run: ~/.venvs/cadquery/bin/python road_layout.py   -> out/road-two-seat.png, .step
"""

from __future__ import annotations

import math

import cadquery as cq

import chassis as c

Part, box, tube, cyl_x, cyl_y = c.Part, c.box, c.tube, c.cyl_x, c.cyl_y

# --- Size target (Aston Martin Vantage ~4465 x 1942 x 1273 mm, wheelbase ~2704; Lotus Evija
# 4459 x 2000 x 1122). mm; x rearward from the front axle, y left, z up --------------------------
# ARCH "mid": Evija-like (George, 2026-12-06: "closer to the evija spiritually since the vantage is
# a front mounted ICE"): cab-forward, battery in the tunnel and in a block behind the seats, short
# nose. ARCH "front": draft 2, cabin set back behind a long Aston-style nose, battery in the tunnel.
ARCH = "mid"
WHEELBASE = 2700.0  # "front"; "mid" sets it from the packaging below
TRACK_F, TRACK_R = 1495.0, 1505.0  # Mazda MX-5 ND subframes, bolted in whole (D15, George 2026-12-06)
REAR_CRUSH_EXTRA = 275.0  # D20 (George 2026-12-06: "Length ok"): rear overhang +250-300 mm for rear crush space
BODY_L_TARGET, BODY_W, BODY_H = 4460.0 + REAR_CRUSH_EXTRA, 1860.0, 1270.0  # R16: no wider than a Lexus NX (~1,865 mm)
TIRE_OD, TIRE_W = 618.0, 205.0  # 205/45R17 (ND 17" size, est.); 4x100 hubs
WHEEL_R = TIRE_OD / 2
RIM_R = 17 * 25.4 / 2
FLOOR_Z = 130.0  # frame floor rail centre; bottom ~117 mm, above the rim bottom (R14)

# --- Occupants: upright road seating (est., 6'2" / 1880 mm occupant sets every dimension) --------
STATURE = 1880.0
RECLINE = 22.0  # seat back from vertical (track car: 28)
H_POINT_ABOVE_HEEL = 260.0  # low sports-car seating
THIGH, SHIN = 0.245 * STATURE, 0.285 * STATURE  # hip-knee, knee-heel (est. fractions)
SIT_H = 0.52 * STATURE  # seat surface to top of head
HIP_HALF, CHEST_D, HEAD_R = 240.0, 260.0, 105.0
HEEL_Z = FLOOR_Z + 20
HIP_Z = HEEL_Z + H_POINT_ABOVE_HEEL
KNEE_RISE = math.radians(10)
KNEE_DX = THIGH * math.cos(KNEE_RISE)
KNEE_Z = HIP_Z + THIGH * math.sin(KNEE_RISE)
HEEL_DX = KNEE_DX + math.sqrt(SHIN**2 - (KNEE_Z - HEEL_Z) ** 2)  # hip to heel, horizontal
PEDAL_REACH = HEEL_DX + 250  # hip to the pedal box front
HEAD_TOP_Z = HIP_Z - 90 + SIT_H * math.cos(math.radians(RECLINE))
BACK_DEPTH = 480.0  # hip to the seat-back bulkhead (reclined shell top clears it)

import os
N_MODULES = int(os.environ.get("N_MODULES", 16))  # D14: 10 in series (~228 V) or 16 (~365 V)
TUNNEL_COLS = int(os.environ.get("TUNNEL_COLS", 4))  # modules on edge side by side in the tunnel
TUNNEL_ROWS = int(os.environ.get("TUNNEL_ROWS", 1))  # D21 (George 2026-12-07, option A): one row between the seats; the row under the scuttle moved to the rear stack
TUNNEL_HALF = TUNNEL_COLS * (c.MOD_T + 6) / 2 + 12  # battery tunnel: modules on edge + walls
SEAT_Y = TUNNEL_HALF + 15 + HIP_HALF + 10  # D20: cockpit clearances trimmed for side crush space
COCKPIT_HALF = SEAT_Y + HIP_HALF + 20
SILL = 150.0  # box sill (side-impact structure) outboard of the cockpit: inner face at COCKPIT_HALF
FRAME_HALF = COCKPIT_HALF + SILL
NOSE_HALF = 360.0  # front suspension box
REAR_HALF = 450.0

# Cockpit between the axles: the wide section ends ahead of the rear tires and starts behind the
# front tires' swept corners; the rest of the wheelbase becomes a long nose (Aston proportions).
X_COWL = max(WHEEL_R + 90, 0.0)  # front of the wide section (front tire + steering sweep)
REAR_LAYERS = int(os.environ.get("REAR_LAYERS", 3))  # "mid": rear block, modules flat, long side across the car
REAR_ROWS = max(0, -(-(N_MODULES - TUNNEL_ROWS * TUNNEL_COLS) // (2 * REAR_LAYERS)))  # rows of 2 x REAR_LAYERS behind the seats
if ARCH == "mid":
    X_FW = X_COWL + 30  # footwell right behind the front wheels' swept path
    HIP_X = X_FW + 40 + PEDAL_REACH
    X_MH = HIP_X + BACK_DEPTH  # seat-back bulkhead
    X_BATT_REAR = X_MH + 30  # rear battery block, behind the bulkhead
    WHEELBASE = X_BATT_REAR + REAR_ROWS * (c.MOD_W + 10) + 20 + WHEEL_R + 70  # block and its frame bay clear the rear tires
else:
    X_MH = WHEELBASE - WHEEL_R - 70  # main hoop / seat-back bulkhead
    HIP_X = X_MH - BACK_DEPTH
    X_FW = HIP_X - PEDAL_REACH - 40  # footwell bulkhead
    X_BATT_REAR = None
X_FH = HIP_X - 820  # windscreen base / A-pillar hoop, ahead of the steering wheel
X_NOSE = -700.0 if ARCH == "mid" else -BODY_L_TARGET + (WHEELBASE + 760)  # front crash structure end; "mid" keeps the nose short (Evija), the tail takes the length
CHAIN_C = c.WHEELBASE - c.motor_x()
X_RB = WHEELBASE + 320 + REAR_CRUSH_EXTRA  # frame end: rear crush rails behind the drive unit (D20)
if ARCH == "mid":  # body grows with the wheelbase: keep the tail 470 mm behind the frame end (as at R16/D20)
    BODY_L_TARGET = X_RB + 470 - (X_NOSE - 160)
MH_HALF = COCKPIT_HALF + 40  # main hoop and battery bay sides; the rear tires (inner edge ~698) start behind them
MH_TOP_Z = HEAD_TOP_Z + 60  # rollover hoop / roof line over the occupants' heads
FH_TOP_Z = MH_TOP_Z - 120
X_FH_TOP = X_FH + (FH_TOP_Z - 480) * math.tan(math.radians(30))  # A-pillar top, along the 30 deg screen
DIFF_Z = WHEEL_R + c.DIFF_RAISE

TUBE_KG_M = 0.96  # track car: 50 kg of tube over ~52 m of frame (mixed sizes)
CRASH_ALLOWANCE_KG = 15.0  # front/rear crush structure and sills for road impacts (est., R15)
# D21: frame mass for the budget from the crash-sized FEA frame, not the outline's tube length:
# crash.py at the 1.2x working target, 2026-12-07 = 269.3 kg of tube (after the D21 clash fixes), +25% nodes/gussets/brackets.
# Re-run crash.py and update this when the frame changes; FRAME_KG=0 falls back to the outline estimate.
FRAME_KG = float(os.environ.get("FRAME_KG", 269.3 * 1.25))


def frame() -> tuple[Part, float]:
    """Outline space frame: nose crash box, front suspension box, wide cockpit from the cowl to the
    seat-back bulkhead with sills, A-pillar hoop, main hoop and roof rails over both seats, rear box
    around the diff and motor. For packaging and a mass estimate only."""
    n = {
        "bh": (X_NOSE, 300), "fs": (-250, NOSE_HALF), "fa": (200, NOSE_HALF), "cw": (X_COWL, FRAME_HALF), "fw": (X_FW, FRAME_HALF),
        "fh": (X_FH, FRAME_HALF), "mh": (X_MH, MH_HALF), "ra": (WHEELBASE - 70, REAR_HALF), "rb": (X_RB, 360),
    }
    if X_BATT_REAR is not None:  # battery bay behind the seats: full width until the block ends
        x_bk = X_BATT_REAR + REAR_ROWS * (c.MOD_W + 10) + 15
        tire_in = TRACK_R / 2 - TIRE_W / 2 - 30  # stay inboard of the rear tires from here back
        n = {**{k: v for k, v in n.items() if k not in ("ra", "rb")}, "bk": (x_bk, MH_HALF),
             "bn": (max(x_bk + 30, WHEELBASE - WHEEL_R - 30), min(MH_HALF, tire_in)), "ra": n["ra"], "rb": n["rb"]}
    lo = {k: FLOOR_Z for k in n}
    hi = {k: (720 if k in ("ra", "rb", "bn") else 480) for k in n}
    hi["mh"] = hi.get("mh", 480)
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
        add((X_COWL, s * COCKPIT_HALF, FLOOR_Z), (X_MH, s * COCKPIT_HALF, FLOOR_Z))
        add((X_COWL, s * FRAME_HALF, FLOOR_Z + 170), (X_MH, s * MH_HALF, FLOOR_Z + 170))
        # hoops: front hoop doubles as the windscreen frame; main hoop spans both seats
        add((X_FH, s * FRAME_HALF, 480), (X_FH_TOP, s * (FRAME_HALF - 160), FH_TOP_Z))
        add((X_MH, s * MH_HALF, 480), (X_MH, s * (FRAME_HALF - 180), MH_TOP_Z))
        add((X_MH, s * (FRAME_HALF - 180), MH_TOP_Z - 40), (X_MH + 420 if X_BATT_REAR is None else n["bk"][0], s * (REAR_HALF if X_BATT_REAR is None else MH_HALF), 720 if X_BATT_REAR is None else 480))  # hoop brace
        add((X_FH_TOP, s * (FRAME_HALF - 160), FH_TOP_Z), (X_MH, s * (FRAME_HALF - 180), MH_TOP_Z))  # roof rail
        # tunnel rails (carry the battery modules)
        add((X_FW, s * TUNNEL_HALF, FLOOR_Z), (X_MH, s * TUNNEL_HALF, FLOOR_Z))
        add((X_FW, s * TUNNEL_HALF, FLOOR_Z + 330), (X_MH, s * TUNNEL_HALF, FLOOR_Z + 330))
    for k in order:  # cross members, floor and top
        add((n[k][0], n[k][1], lo[k]), (n[k][0], -n[k][1], lo[k]))
        add((n[k][0], n[k][1], hi[k]), (n[k][0], -n[k][1], hi[k]))
    add((X_FH_TOP + 30, FRAME_HALF - 160, FH_TOP_Z), (X_FH_TOP + 30, -(FRAME_HALF - 160), FH_TOP_Z))
    add((X_MH, FRAME_HALF - 180, MH_TOP_Z), (X_MH, -(FRAME_HALF - 180), MH_TOP_Z))
    for s in (1, -1):  # floor diagonals in each cockpit bay
        add((X_COWL, s * FRAME_HALF, FLOOR_Z), (X_MH, -s * TUNNEL_HALF, FLOOR_Z))
    mass = FRAME_KG or length / 1000 * TUBE_KG_M * 1.25 + CRASH_ALLOWANCE_KG
    return Part(f"frame outline (est., {length / 1000:.0f} m of tube; mass {'crash-sized FEA' if FRAME_KG else 'from length'})", cq.Compound.makeCompound(tubes), round(mass, 1), "#e67e22"), length


def occupant(y: float, who: str) -> list[Part]:
    """Upright road seating: torso box reclined RECLINE, head, thighs rising 10 deg to the knee,
    shins down to the heel on the floor; seat base and back."""
    hip = cq.Vector(HIP_X, y, HIP_Z)
    th = SIT_H - 90 - 2 * HEAD_R
    torso = cq.Solid.makeBox(CHEST_D, 2 * (HIP_HALF - 20), th, cq.Vector(HIP_X - CHEST_D / 2, y - (HIP_HALF - 20), HIP_Z))
    torso = torso.rotate(hip, hip + cq.Vector(0, 1, 0), RECLINE)
    a = math.radians(RECLINE)
    head = cq.Solid.makeSphere(HEAD_R, cq.Vector(HIP_X + (th + HEAD_R) * math.sin(a), y, HEAD_TOP_Z - HEAD_R))
    limbs = []
    for dy in (-110, 110):
        knee = cq.Vector(HIP_X - KNEE_DX, y + dy, KNEE_Z)
        heel = cq.Vector(HIP_X - HEEL_DX, y + dy, HEEL_Z + 40)
        h = cq.Vector(HIP_X, y + dy, HIP_Z)
        limbs.append(cq.Solid.makeCylinder(80, (knee - h).Length, h, (knee - h).normalized()))
        limbs.append(cq.Solid.makeCylinder(60, (heel - knee).Length, knee, (heel - knee).normalized()))
        limbs.append(box(heel.x - 230, heel.x + 30, y + dy - 50, y + dy + 50, HEEL_Z, HEEL_Z + 90))  # foot
    body = Part(f"{who} (6'2\", upright, est.)", cq.Compound.makeCompound([torso, head] + limbs), 100.0, "#2980b9")
    base = box(HIP_X - 200, HIP_X + 120, y - HIP_HALF, y + HIP_HALF, HEEL_Z + 60, HIP_Z - 60)
    bx = HIP_X + CHEST_D / 2 + 10
    back = cq.Solid.makeBox(40, 2 * HIP_HALF, 700, cq.Vector(bx, y - HIP_HALF, HIP_Z - 60))
    back = back.rotate(cq.Vector(bx, y, HIP_Z - 60), cq.Vector(bx, y + 1, HIP_Z - 60), RECLINE)
    seat = Part(f"{who} ND seat with side air bag + pre-tensioner belt (donor, est. mass)", cq.Compound.makeCompound([base, back]), 15.0, "#7f8c8d")
    return [body, seat]


def occupants() -> list[Part]:
    out = occupant(SEAT_Y, "driver") + occupant(-SEAT_Y, "passenger")
    wc = cq.Vector(HIP_X - 470, SEAT_Y, HIP_Z + 330)
    wheel = cq.Solid.makeCylinder(185, 30, wc, cq.Vector(1, 0, 0.35).normalized())
    column = tube(tuple(wc), (0, 200, 200), 22)  # to the rack ahead of the front axle
    out.append(Part("ND steering wheel with driver air bag, column, clock spring (donor, est. mass)", cq.Compound.makeCompound([wheel, column]), 9.0, "#34495e"))
    px = HIP_X - PEDAL_REACH
    out.append(Part("pedal box (est.)", box(px - 150, px + 10, SEAT_Y - 150, SEAT_Y + 150, HEEL_Z, HEEL_Z + 280), 5.0, "#e74c3c"))
    return out


def battery() -> list[Part]:
    """Tunnel: TUNNEL_COLS modules on their long edge side by side, TUNNEL_ROWS rows, counted back
    from the second tunnel slot (between the seats, clear of the scuttle, dash beam and HVAC, so they
    lift straight up once the console cover is off; D21). "mid" adds a block behind the seats:
    modules lying flat, long side across the car, REAR_LAYERS high, REAR_ROWS deep, until N_MODULES
    are placed."""
    L, W, T = c.MOD_L, c.MOD_W, c.MOD_T
    x0 = X_FW + 20  # tunnel slot 1 (under the scuttle) starts at the footwell bulkhead
    parts = []
    y_start = -TUNNEL_COLS * (T + 6) / 2 + 3
    slots = [x0 + L + 10, x0]  # slot 2 (between the seats) fills first
    for x in sorted(slots[:TUNNEL_ROWS]):
        for j in range(TUNNEL_COLS):
            if len(parts) >= N_MODULES:
                break
            y0 = y_start + j * (T + 6)
            parts.append(Part(f"module {len(parts) + 1} (tunnel)", box(x, x + L, y0, y0 + T, FLOOR_Z + 15, FLOOR_Z + 15 + W), c.MOD_MASS, "#c0392b"))
    if X_BATT_REAR is not None:
        for r in range(REAR_ROWS):
            for k in range(REAR_LAYERS):
                for y0 in (-L - 5, 5):
                    if len(parts) >= N_MODULES:
                        break
                    x = X_BATT_REAR + r * (W + 10)
                    z = FLOOR_Z + 15 + k * (T + 6)
                    parts.append(Part(f"module {len(parts) + 1} (behind seats)", box(x, x + W, y0, y0 + L, z, z + T), c.MOD_MASS, "#c0392b"))
    return parts


def wheels() -> list[Part]:
    parts = []
    for x, tr, tag in ((0.0, TRACK_F, "front"), (WHEELBASE, TRACK_R, "rear")):
        for s in (1, -1):
            yc = s * tr / 2
            tire = cyl_y(x, yc, WHEEL_R, WHEEL_R, TIRE_W).cut(cyl_y(x, yc, WHEEL_R, RIM_R, TIRE_W + 2))
            parts.append(Part(f"{tag} tire 205/45R17 (est.)", tire, 9.0, "#1e1e1e"))
            parts.append(Part(f"{tag} wheel 17x7 4x100 (est.)", cyl_y(x, yc, WHEEL_R, RIM_R, TIRE_W - 20), 8.5, "#b2bec3"))
            parts.append(Part(f"{tag} upright, hub, brake, links, damper (est.)", box(x - 40, x + 40, yc - s * 160 - 20, yc - s * 160 + 20, WHEEL_R - 140, WHEEL_R + 140), 12.0, "#7f8c8d"))
    return parts


SDU_DIMS = (450.0, 620.0, 380.0)  # x, y, z envelope of a Tesla Model S small drive unit (est., not sourced)
SDU_MASS = 75.0  # est.; mass not found in the 2026-12-06 search (design-spec D2)


def drivetrain() -> list[Part]:
    """Tesla Model S small drive unit (D2): motor, inverter, reduction and diff in one, output on the
    rear axle line, motor body ahead of the axle. Halfshafts to the rear hubs."""
    dx, dy, dz = SDU_DIMS
    zc = WHEEL_R + 25  # output slightly above the hub line: clears the rear floor cross member
    sdu = box(WHEELBASE - dx + 120, WHEELBASE + 120, -dy / 2, dy / 2, zc - dz / 2, zc + dz / 2)
    hub_y = TRACK_R / 2 - 110
    shafts = [tube((WHEELBASE, s * dy / 2, zc), (WHEELBASE, s * hub_y, WHEEL_R), 28) for s in (1, -1)]
    return [Part("Tesla Model S small drive unit (est. size, mass)", sdu, SDU_MASS, "#2c3e50"),
            Part("halfshafts + CV joints", cq.Compound.makeCompound(shafts), 8.0, "#95a5a6")]


def road_equipment() -> list[Part]:
    """R11 items. Masses are estimates."""
    w = FRAME_HALF - 190
    screen = box(X_FH + 20, X_FH + 28, -w, w, 480, FH_TOP_Z - 30)
    screen = screen.rotate(cq.Vector(X_FH + 20, 0, 480), cq.Vector(X_FH + 20, 1, 480), 30)
    xb, xr = X_NOSE - 140, X_RB + 160
    bumpers = [tube((xb, -700, 330), (xb, 700, 330), 50), tube((xr, -720, 400), (xr, 720, 400), 50)]
    bumpers += [tube((xb, s * 260, 330), (X_NOSE - 15, s * 260, 330), 40) for s in (1, -1)]  # crush cans
    bumpers += [tube((xr, s * 330, 400), (X_RB, s * 330, 400), 40) for s in (1, -1)]
    lamps = [cyl_x(X_NOSE + 120, s * 720, 560, 70, 60) for s in (1, -1)] + [box(X_RB + 150, X_RB + 175, s * 760 - 80, s * 760 + 80, 620, 680) for s in (1, -1)]
    mirrors = [box(X_FH + 150, X_FH + 170, *sorted((s * (BODY_W / 2), s * (BODY_W / 2 + 110))), 820, 900) for s in (1, -1)]
    return [
        Part("windscreen, laminated glass + wiper (est.)", screen, 12.0, "#74b9ff"),
        Part("bumpers + crush cans (est.)", cq.Compound.makeCompound(bumpers), 10.0, "#636e72"),
        Part("lights, horn, mirrors, wiring (est.)", cq.Compound.makeCompound(lamps + mirrors), 8.0, "#fdcb6e"),
    ]


def body_outline() -> Part:
    """Body envelope at the target size, drawn as an outline (the styled surface comes later).
    Mass: ~12 m2 of panels at 2.5 kg/m2 (fibreglass) + 30% for doors, hinges, latches, mounts (est.)."""
    x0, x1 = X_NOSE - 160, X_NOSE - 160 + BODY_L_TARGET
    yw, z0, z1 = BODY_W / 2, 150.0, BODY_H
    belt = 820.0
    pts = [(x0, -yw * 0.8, z0), (x1, -yw * 0.85, z0)]
    edges = []
    for s in (1, -1):
        y = s * yw
        edges += [((x0 + 100, y * 0.85, z0), (x1 - 60, y * 0.9, z0)), ((x0, y * 0.8, 520), (x1, y * 0.85, 620)),
                  ((x0 + 300, y * 0.95, belt - 200), (x1 - 150, y, belt)),  # shoulder line
                  ((X_FH - 50, y * 0.72, belt), (X_FH + 300, y * 0.62, z1 - 40)), ((X_FH + 300, y * 0.62, z1 - 40), (X_MH + 150, y * 0.6, z1)),  # greenhouse
                  ((X_MH + 150, y * 0.6, z1), (x1 - 300, y * 0.8, belt + 40))]
    edges += [((x0, yw * 0.8, 520), (x0, -yw * 0.8, 520)), ((x1, yw * 0.85, 620), (x1, -yw * 0.85, 620))]
    del pts
    shell = cq.Compound.makeCompound([tube(p, q, 8) for p, q in edges])
    return Part(f"body outline {BODY_L_TARGET / 1000:.2f} x {BODY_W / 1000:.2f} x {BODY_H / 1000:.2f} m (est. 12 m2)", shell, round(12 * 2.5 * 1.3, 1), "#a29bfe")


def systems() -> list[Part]:
    """HV box and charger ahead of the footwells (long-nose bay), radiator at the nose, LV at the
    rear. Positions are packaging guesses."""
    bay = (X_COWL + X_FW) / 2 if ARCH == "front" else 250.0  # "mid": behind the front axle above the crossmember, out of the front crush zone (D20)
    return [
        Part("HV box (contactors, fuse, IMD, BMS)", box(bay - 180, bay + 40, -150, 150, FLOOR_Z + 290, FLOOR_Z + 450), 6.0, "#c0392b"),
        Part("charger 6.6 kW + J1772 inlet (est.)", box(bay - 180, bay + 30, -150, 150, FLOOR_Z + 170, FLOOR_Z + 270), 8.0, "#e17055"),
        Part("radiator + fan, nose-mounted (est.)", box(X_NOSE + 50, X_NOSE + 90, -260, 260, 200, 460), 6.0, "#3498db"),
        Part("coolant pump + lines (est.)", cyl_x(X_NOSE + 200, 260, 240, 35, 120), 4.0, "#3498db"),
        Part("DC-DC + 12 V battery", box(WHEELBASE + 140, WHEELBASE + 260, 200, 255, FLOOR_Z + 260, FLOOR_Z + 400), 3.5, "#27ae60"),
        Part("interior: floor, tunnel cover, dash, trim (est.)", box(X_FW, X_MH, -5, 5, FLOOR_Z - 15, FLOOR_Z - 12), 20.0, "#dfe6e9"),
        Part("misc (HV/LV wiring, lines, fasteners) (est.)", cq.Solid.makeSphere(1, cq.Vector(X_MH, 0, 350)), 15.0, "#ffffff"),
    ]


def cabin_systems() -> list[Part]:
    """R17 (George 2026-12-07): HVAC and air bags from donors, not custom. MX-5 ND parts follow the
    ND's own arrangement (manual: HVAC BASIC SYSTEM LOCATION INDEX SM1664650): A/C unit (evaporator +
    heater core) under the scuttle ahead of the passenger, blower outboard of it, air distribution unit
    on the centreline over the tunnel; SAS module behind the seats and two crash zone sensors at the bumper
    corners (AIR BAG SYSTEM LOCATION INDEX SM1664821). Electric-drive substitutes in the front bay: HV electric A/C
    compressor and HV coolant heater (donor TBD: Tesla or CX-90 PHEV). Sizes and masses are estimates
    until measured on a donor; positions are packaging, not Mazda's coordinates."""
    py = -SEAT_Y  # passenger side (LHD)
    bay = 250.0
    return [
        Part("ND A/C unit: evaporator + heater core (donor, est. size)", box(X_FW + 40, X_FW + 330, py - 115, py + 245, FLOOR_Z + 170, FLOOR_Z + 430), 8.0, "#00b894"),
        Part("ND blower + blower fan controller (donor, est. size)", box(X_FW + 70, X_FW + 290, -COCKPIT_HALF + 25, py - 115, FLOOR_Z + 190, FLOOR_Z + 410), 3.0, "#00b894"),
        Part("ND air distribution unit + ducts (donor, est. size)", box(X_FW + 90, X_FW + 350, -200, 200, FLOOR_Z + 365, FLOOR_Z + 490), 2.0, "#00b894"),
        Part("ND passenger air bag module (donor, est. size)", box(X_FH + 225, X_FH + 335, py - 150, py + 150, FLOOR_Z + 590, FLOOR_Z + 670), 3.0, "#e84393"),
        Part("ND SAS (air bag + DSC sensor) control module behind the seats (donor)", box(X_MH - 120, X_MH - 40, -60, 60, FLOOR_Z + 360, FLOOR_Z + 405), 0.6, "#e84393"),
        Part("ND crash zone sensors x2, front bumper corners (donor)", cq.Compound.makeCompound([box(X_NOSE + 100, X_NOSE + 140, s * 250 - 30, s * 250 + 30, 420, 470) for s in (1, -1)]), 0.3, "#e84393"),
        Part("ND side air bag sensors in the sills (donor)", cq.Compound.makeCompound([box(HIP_X - 40, HIP_X + 40, s * (COCKPIT_HALF + 75) - 30, s * (COCKPIT_HALF + 75) + 30, FLOOR_Z + 120, FLOOR_Z + 200) for s in (1, -1)]), 0.4, "#e84393"),
        Part("dash: column bracket, air bag and HVAC mounts (est.)", box(X_FH + 175, X_FH + 225, -COCKPIT_HALF, COCKPIT_HALF, FLOOR_Z + 550, FLOOR_Z + 590), 2.0, "#636e72"),
        Part("HV electric A/C compressor (donor TBD, est.)", box(bay - 190, bay + 50, -340, -170, FLOOR_Z + 170, FLOOR_Z + 340), 8.0, "#00b894"),
        Part("HV coolant heater for the heater core (donor TBD, est.)", box(bay - 190, bay + 50, 170, 340, FLOOR_Z + 300, FLOOR_Z + 420), 4.0, "#00b894"),
        Part("A/C condenser + receiver-drier, nose (est.)", box(X_NOSE + 15, X_NOSE + 45, -260, 260, 200, 460), 4.0, "#00b894"),
        Part("refrigerant + heater lines through the footwell bulkhead (est.)", cq.Compound.makeCompound([tube((X_NOSE + 45, -200, 300), (bay - 190, -250, FLOOR_Z + 250), 16), tube((bay + 50, -250, FLOOR_Z + 250), (X_FW + 40, py, FLOOR_Z + 300), 16), tube((bay + 50, 250, FLOOR_Z + 360), (X_FW + 40, py + 200, FLOOR_Z + 250), 16)]), 2.0, "#00b894"),
    ]


def build() -> list[Part]:
    fr, _ = frame()
    return [fr] + battery() + occupants() + wheels() + drivetrain() + road_equipment() + [body_outline()] + systems() + cabin_systems()


def clashes(parts: list[Part]) -> list[str]:
    out = []
    skip = ("misc", "body outline", "interior")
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
    car = [p for p in parts if "6'2" not in p.name]
    with_driver = [p for p in parts if not p.name.startswith("passenger (")]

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
    print(f"wheelbase {WHEELBASE:.0f}; tracks {TRACK_F:.0f}/{TRACK_R:.0f}; cowl x {X_COWL:.0f}, footwell x {X_FW:.0f}, hip x {HIP_X:.0f}, seat back x {X_MH:.0f}")
    print(f"hip z {HIP_Z:.0f}, head top z {HEAD_TOP_Z:.0f}, roof/hoop z {MH_TOP_Z:.0f}; arch {ARCH}; front overhang {-(X_NOSE - 160):.0f} mm")
    mods = [p for p in parts if p.name.startswith("module")]
    print(f"battery: {len(mods)} Tesla modules, {len(mods) * 5.3:.0f} kWh nominal, {len(mods) * c.MOD_MASS:.0f} kg")
    print(f"seat centres y = +-{SEAT_Y:.0f} mm; tunnel {2 * TUNNEL_HALF:.0f} mm wide; floor bottom {FLOOR_Z - 12.7:.0f} mm, rim bottom {WHEEL_R - RIM_R:.0f} mm")
    cl = clashes(parts)
    print("clashes:" if cl else "clashes: none")
    for line in cl:
        print("  " + line)
    c.render(parts, c.OUT / "road-two-seat.png", x_range=(X_NOSE - 250, X_NOSE - 250 + 4900),
             heading=f"07-011 two-seat roadster, packaging draft 3 ({ARCH}-battery, Evija-like; upright seating); 6'2\" occupants")
    asm = cq.Assembly(name="road-two-seat")
    for i, p in enumerate(parts):
        if not p.name.startswith("misc"):
            asm.add(p.solid, name=f"{i:02d} {p.name}", color=cq.Color(p.color))
    asm.save(str(c.OUT / "road-two-seat.step"))


if __name__ == "__main__":
    main()
