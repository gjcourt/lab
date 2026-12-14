"""Single-seat racer at ~400 V: three battery layouts compared (07-011, design-spec D22).

George, 2026-12-11: back to a single-seat FSAE-inspired racer with the Tesla Model S small drive unit,
16 Tesla Model S modules in series (~365 V nominal, ~85 kWh, 400 kg) and Mazda MX-5 ND suspension
(17" wheels, ND track). This is a **layout sketch**: boxes for the big masses, placed to compare where
the 16 modules can go. No frame geometry, no FEA. Masses marked est. are estimates; the frame mass is
a placeholder scaled from the outline size, so treat mass differences between layouts as rough.

Layouts:
  A  side pods       8 modules each side of the cockpit, flat, 2 long x 1 across x 4 high
  B  behind driver   one block between the seat back and the drive unit, 2 across x 2 rows x 4 high
  C  floor + pods    4 flat under the driver (2 x 2), 6 each side in lower pods (2 long x 3 high)

Run: python3 single_layouts.py   -> prints the comparison, writes out/single-layouts.json
Coordinates: mm; x rearward from the front axle, y left, z up from the ground.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

# --- Parts (sources in the spec; est. = estimate) ---------------------------------------------
MOD_L, MOD_W, MOD_T, MOD_KG = 665.5, 302.3, 78.7, 25.0  # Tesla Model S module (EV West listing)
GAP = 8.0  # between modules: insulation, cooling plate edge, straps (est.)
SDU = (450.0, 620.0, 380.0)  # x, y, z envelope of the small drive unit (est., not sourced)
SDU_KG = 75.0  # est.; mass still unconfirmed (design-spec D2)
SDU_AHEAD = 330.0  # motor body ahead of the rear axle line (est.)
TRACK_F, TRACK_R = 1495.0, 1505.0  # MX-5 ND (D15)
TIRE_OD, TIRE_W = 618.0, 205.0  # 205/45R17 (est.)
R = TIRE_OD / 2
FLOOR = 70.0  # underside of the floor/battery trays: track-car ride height (est.)
TRAY = 12.0  # tray floor and wall allowance under/around each module stack

# Driver: 6'2" (1880 mm), 100 kg. Seating model from drafts 0-3 (chassis.py): 28 deg recline, head
# centre = hip + torso direction x (0.52*stature - 2*helmet_r + 40), main hoop 465 mm behind the hip,
# hip-to-sole 0.59*stature. Fixed 2026-12-11: the earlier box model put the head ahead of the hip and
# ran the legs through the ND front crossmember. Legs now rise steeply enough to pass over the
# crossmember (George 2026-12-11: legs over the crossmember, "Yes go ahead").
DRIVER_KG = 100.0
STATURE = 1880.0
RECLINE = math.radians(28)
HELMET_R = 150.0
LEG_LEN = 0.59 * STATURE  # hip to sole
SOLE_X = -380.0  # soles ahead of the front axle, as in draft 3 (-397)
HIP_ABOVE_SEAT = 110.0  # hip point above the seat floor (est.)
HIP_TO_HOOP = 465.0  # draft 3
LEG_HALF_T = 70.0  # leg axis to underside (thigh/calf, est.)
LEG_DEG = 12  # working leg rise. 2026-12-11: 20 deg (12 deg on the tray floor -> ~2,680 mm wheelbase, 20 -> ~2,310).
# 2026-12-14 (George, comfort; seat_study.py): seat raised 75 mm so 12 deg legs clear the crossmember with the feet where
# they were: hip angle 98 -> 106 deg, wheelbase +53 mm, head +75 mm, CG +8 mm, ~+0.2 s and +0.8% energy a lap (est.)
SEAT_RAISE = 75.0  # seat floor above the tray top
LEG_CLEAR = 45.0  # leg underside above the crossmember top: footwell floor tube + gap (est.)
# ND front crossmember envelope relative to the front wheel centre (estimated 2026-12-11 from the
# underbody mount heights - C +15, E -20, F -65 mm vs a stock wheel centre - and the steering-gear
# exploded view: the rack hangs under the front cross-tube; corner towers are outboard).
XMEM = [  # (x0, x1, half-width y0..y1, z_bottom, z_top) with z relative to the wheel centre
    (-250.0, 100.0, 0.0, 330.0, -160.0, 20.0),  # front cross-tube + centre, rack below it
    (100.0, 250.0, 0.0, 330.0, -160.0, -20.0),  # centre section behind the axle (E mount -20)
    (250.0, 420.0, 0.0, 330.0, -160.0, -65.0),  # rear of the centre section (F mount -65)
    (-250.0, 450.0, 330.0, 560.0, -160.0, 120.0),  # side rails + corner towers (outboard)
]
COCKPIT_HALF = 300.0  # cockpit inner half-width at the hips (FSAE template ~ +-275, est.)
FRAME_SIDE = 30.0  # side frame tube between cockpit and pods

# Common masses (est.): ND corners, wheels, steering, brakes; HV and LV parts; body panels.
ND_FRONT_KG = 60.0  # front subframe, arms, uprights, hubs, brakes, rack (est.)
ND_REAR_KG = 50.0  # rear subframe, arms, uprights, hubs, brakes (est.)
WHEEL_KG = 17.0  # 17" wheel + tire, each (est.)
HV_LV_KG = 45.0  # BMS, HV box, contactors, charger inlet, DC-DC, 12 V battery, wiring, cooling (est.)
RAD_KG = 8.0  # B-V: radiator + fan in the nose, plus the longer hoses and coolant to reach it (est.; the draft-2 radiator + fan was 4 kg)
CRASH_BOX = json.loads((Path(__file__).parent / "out" / "crash-box.json").read_text())  # crash_box.py (run it first)
_AIP_X0 = CRASH_BOX["aip"]["x"][0]
RAD_BOX = (_AIP_X0 - 190.0, _AIP_X0 - 10.0, -220.0, 220.0, 640.0, 760.0)  # x, y, z: ahead of the plate, above the crash box (est.)
SEAT_KG = 12.0
BODY_KG_PER_M2 = 3.0  # fibreglass panels incl. mounts (est.)
TUBE_KG_PER_M = 1.6  # heavier tube than drafts 0-3 (0.96) for ~3x the mass (placeholder)


def box(name, group, x0, x1, y0, y1, z0, z1, kg, color, lift=None):
    return dict(name=name, group=group, x=[x0, x1], y=[y0, y1], z=[z0, z1], kg=kg, color=color, lift=lift)


def leg_clearance(theta, hip_z, sole_x=SOLE_X):
    """Worst gap between the leg underside and the crossmember top (centre pieces only, |y| < 330)."""
    hip_x = sole_x + LEG_LEN * math.cos(theta)
    worst = 1e9
    for x0, x1, y0, _y1, _zb, zt in XMEM:
        if y0 > 0:
            continue
        for x in (x0, x1):
            if sole_x <= x <= hip_x:
                under = hip_z + (hip_x - x) * math.tan(theta) - LEG_HALF_T
                worst = min(worst, under - (R + zt))
    return worst


def driver(floor_z):
    """Driver envelope from the seat floor height. Returns parts, firewall x, head top, leg info."""
    floor_z = floor_z + SEAT_RAISE
    hip_z = floor_z + HIP_ABOVE_SEAT
    # flattest legs that clear the crossmember (comfort, pedal reach), then the most forward hip
    best = None
    for d in (LEG_DEG,):
        th = math.radians(d)
        for sx in range(-400, 201, 10):
            if leg_clearance(th, hip_z, sx) >= LEG_CLEAR:
                hx = sx + LEG_LEN * math.cos(th)
                if best is None or hx < best[0] - 1:
                    best = (hx, th, sx)
                break
    hip_x, theta, sole_x = best
    reach = 0.52 * STATURE - 2 * HELMET_R + 40
    head_x = hip_x + reach * math.sin(RECLINE)
    head_z = hip_z + reach * math.cos(RECLINE)
    head_top = head_z + HELMET_R
    hoop_x = hip_x + HIP_TO_HOOP
    parts = []
    # legs as three boxes along the leg line (thigh, shin, feet)
    for i, (f0, f1, kg) in enumerate(((0.0, 0.45, 20.0), (0.45, 0.9, 9.0), (0.9, 1.0, 3.0))):
        xa = hip_x - LEG_LEN * math.cos(theta) * f0
        xb = hip_x - LEG_LEN * math.cos(theta) * f1
        za = hip_z + LEG_LEN * math.sin(theta) * f0
        zb = hip_z + LEG_LEN * math.sin(theta) * f1
        name = ("driver thighs", "driver shins", "driver feet")[i]
        parts.append(box(f"{name} (6'2\", legs up {math.degrees(theta):.0f} deg, est.)", "driver", xb, xa, -170, 170,
                         min(za, zb) - LEG_HALF_T, max(za, zb) + LEG_HALF_T * (1.6 if i == 2 else 1), kg, "#f0b27a"))
    parts += [
        box("driver torso (28 deg recline)", "driver", hip_x - 120, head_x - 40, -230, 230, hip_z - 60, head_z - 120, 60.0, "#f0b27a"),
        box("driver head + helmet", "driver", head_x - HELMET_R, head_x + HELMET_R, -HELMET_R, HELMET_R, head_z - HELMET_R, head_top, 8.0, "#f5cba7"),
        box("seat", "chassis", hip_x - 250, hip_x + 260, -COCKPIT_HALF + 20, COCKPIT_HALF - 20, floor_z, floor_z + 25, SEAT_KG, "#7f8c8d"),
    ]
    info = dict(leg_deg=round(math.degrees(theta)), hip_x=round(hip_x), head_top=round(head_top), hoop_x=round(hoop_x),
                leg_clear=round(leg_clearance(theta, hip_z, sole_x)), sole_x=round(sole_x))
    return parts, hoop_x + 30, head_top, info


def modules_grid(prefix, x0, y0, z0, nx, ny, nz, along_x=True, lift="from above"):
    """nx x ny x nz modules laid flat. along_x: long side along the car."""
    lx, ly = (MOD_L, MOD_W) if along_x else (MOD_W, MOD_L)
    out = []
    for k in range(nz):
        for i in range(nx):
            for j in range(ny):
                x = x0 + i * (lx + GAP)
                y = y0 + j * (ly + GAP)
                z = z0 + k * (MOD_T + GAP)
                out.append(box(f"{prefix} module", "battery", x, x + lx, y, y + ly, z, z + MOD_T, MOD_KG, "#c0392b", lift))
    return out


def extent(parts, axis):
    lo = min(p[axis][0] for p in parts)
    hi = max(p[axis][1] for p in parts)
    return lo, hi


def common(wb, frame_parts):
    hub = []
    for x, t in ((0.0, TRACK_F), (wb, TRACK_R)):
        for s in (1, -1):
            yc = s * t / 2
            hub.append(dict(name="17\" wheel + tyre (ND)", group="wheel", wheel=True, x=[x - R, x + R], y=[yc - TIRE_W / 2, yc + TIRE_W / 2], z=[0, TIRE_OD], kg=WHEEL_KG, color="#222"))
    nd = [
        *[box("ND front crossmember / rack zone (envelope est. from drawings)", "chassis", x0, x1,
              (-y1 if y0 == 0 else (y0 if s_ > 0 else -y1)), (y1 if (y0 == 0 or s_ > 0) else -y0),
              R + zb, R + zt, ND_FRONT_KG * (0.5 / sum(1 for q in XMEM if q[2] == 0) if y0 == 0 else 0.25), "#2980b9")
          for (x0, x1, y0, y1, zb, zt) in XMEM for s_ in ((1,) if y0 == 0 else (1, -1))],
        box("ND rear subframe + suspension + brakes (donor, est.)", "chassis", wb - 250, wb + 250, -560, 560, 120, 420, ND_REAR_KG, "#2980b9"),
    ]
    zc = R + 25
    sdu = box("Tesla small drive unit (est. size + mass)", "drive", wb - SDU_AHEAD, wb - SDU_AHEAD + SDU[0], -SDU[1] / 2, SDU[1] / 2, zc - SDU[2] / 2, zc + SDU[2] / 2, SDU_KG, "#2c3e50")
    return hub + nd + [sdu] + frame_parts


def frame_and_body(name, parts, wb, head_top):
    """Placeholder frame (mass from outline size) and body skin (mass from area). Drawn as a wire box."""
    x0, x1 = -450.0, wb + 400.0
    _, ymax = extent([p for p in parts if p["group"] in ("battery", "driver", "chassis")], "y")
    half = max(ymax + 25, 560.0)
    hoop_z = head_top + 60
    L = x1 - x0
    # Four longitudinal rails + side rails at mid height + hoops/bulkheads every ~450 mm (crude outline length).
    rails = 6 * L / 1000
    rings = (L / 450) * (4 * half + 2 * 450) / 1000
    hoops = 2 * (2 * hoop_z + 2 * 300) / 1000
    tube_m = rails + rings + hoops
    frame_kg = round(tube_m * TUBE_KG_PER_M * 1.25, 1)  # +25% nodes, gussets, brackets (as drafts 0-3)
    area = (2 * L * 450 + 2 * L * 2 * half * 0.7) / 1e6  # sides + top/bottom-ish (est.)
    body_kg = round(area * BODY_KG_PER_M2, 1)
    frame = box(f"frame (placeholder, ~{tube_m:.0f} m of tube)", "frame", x0, x1, -half, half, FLOOR, 560, frame_kg, "#e67e22")
    frame["wire"] = True
    hoop = box("main hoop line", "frame", wb * 0 + head_top * 0 + parts_bulkhead(parts) - 30, parts_bulkhead(parts), -300, 300, FLOOR, hoop_z, 0.0, "#e67e22")
    hoop["wire"] = True
    body = box("body panels (est.)", "body", x0, x1, -half - 15, half + 15, FLOOR - 5, 600, body_kg, "#bdc3c7")
    body["wire"] = True
    body["hidden"] = True
    # over the drive unit, 10 mm above its top (was z 470-600, 54 mm into it), behind the rear damper-top cross tube
    hv_z0 = R + 25 + SDU[2] / 2 + 10  # drive unit centre zc + half its height + 10
    hv = box("HV box, BMS, DC-DC, 12 V, cooling (est.)", "chassis", wb - 10, wb + 370, -250, 250, hv_z0, hv_z0 + 130, HV_LV_KG, "#8e44ad")
    return [frame, hoop, body, hv], 2 * half


def parts_bulkhead(parts):
    return max(p["x"][1] for p in parts if p["group"] == "driver") + 100


def layout_A():
    """Side pods: 8 per side, flat, long side along the car, 2 long x 1 across x 4 high."""
    drv, bulk, head, dinfo = driver(FLOOR + TRAY)
    y_in = COCKPIT_HALF + FRAME_SIDE + TRAY
    x0 = R + 70  # pods start behind the front tyre
    mods = []
    for s in (1, -1):
        y0 = y_in if s > 0 else -y_in - MOD_W
        mods += modules_grid("side-pod", x0, y0, FLOOR + TRAY, 2, 1, 4, True, "yes, straight up once the pod top is off")
    pod_end = x0 + 2 * MOD_L + GAP + TRAY
    wb = max(pod_end + R + 70, bulk + 40 + SDU_AHEAD)
    return "A", "Side pods", drv + mods, wb, head, bulk, dinfo


def layout_B():
    """Behind the driver: modules flat with the long side across the car, 2 across x 2 rows x 4 high."""
    drv, bulk, head, dinfo = driver(FLOOR + TRAY)
    x0 = bulk + 30
    mods = modules_grid("rear-block", x0, -(MOD_L + GAP / 2), FLOOR + TRAY, 2, 2, 4, False, "yes, straight up with the rear deck off")
    block_end = x0 + 2 * MOD_W + GAP + TRAY
    wb = max(block_end + 40 + SDU_AHEAD, block_end + R + 60)  # drive unit behind; block also clears the rear tyres
    return "B", "Behind the driver", drv + mods, wb, head, bulk, dinfo


def layout_C():
    """Floor + pods: 4 flat under the driver (2 long x 2 across), 6 per side in pods 2 long x 3 high."""
    floor_top = FLOOR + TRAY + MOD_T + 10
    drv, bulk, head, dinfo = driver(floor_top)
    hip_x = dinfo["hip_x"]
    under = modules_grid("under-seat", hip_x - 2 * MOD_L - GAP + 220, -(MOD_W + GAP / 2), FLOOR + TRAY, 2, 2, 1, True,
                         "no: the seat and cockpit floor come out first (or drop from below)")
    y_in = COCKPIT_HALF + FRAME_SIDE + TRAY
    x0 = R + 70
    mods = []
    for s in (1, -1):
        y0 = y_in if s > 0 else -y_in - MOD_W
        mods += modules_grid("side-pod", x0, y0, FLOOR + TRAY, 2, 1, 3, True, "yes, straight up once the pod top is off")
    pod_end = x0 + 2 * MOD_L + GAP + TRAY
    wb = max(pod_end + R + 70, bulk + 40 + SDU_AHEAD)
    return "C", "Under the driver + pods", drv + under + mods, wb, head, bulk, dinfo


# --- Chevy Volt gen 2 pack (D22, George 2026-12-11: "Volt that we just researched") -------------
# 96s2p LG Chem 26 Ah cells (52 Ah), ~355 V nominal, 18.4 kWh, 183 kg with its case (TU Delft).
# The OEM pack is a ~1.6 m T. Assumption, unverified: its (probably three) sections can be re-boxed
# into one block behind the driver. Block size is an estimate from the OEM envelope
# (63 x 15.75 x 11.8 in tunnel + 35.4 in rear T, secondary source).
VOLT_KG = 183.0
VOLT_BLOCK = (520.0, 1000.0, 460.0)  # x, y, z (est.)


def layout_B_volt(hv_nose=False):
    """B with the Volt pack re-boxed behind the driver."""
    drv, bulk, head, dinfo = driver(FLOOR + TRAY)
    x0 = bulk + 30
    bx, by, bz = VOLT_BLOCK
    pack = [box("Chevy Volt gen 2 pack, re-boxed (183 kg; block size est.)", "battery", x0, x0 + bx, -by / 2, by / 2, FLOOR + TRAY, FLOOR + TRAY + bz, VOLT_KG, "#c0392b",
                "yes, as one block or by section once the rear deck is off (sections unconfirmed)")]
    block_end = x0 + bx + TRAY
    wb = max(block_end + 40 + SDU_AHEAD, block_end + R + 60)
    key, title = ("B-V2", "Behind, Volt, HV in nose") if hv_nose else ("B-V", "Behind the driver, Volt pack")
    return key, title, drv + pack, wb, head, bulk, dinfo


def stats(key, title, parts, wb, head, bulk, dinfo, hv_nose=False):
    extra, width = frame_and_body(title, parts, wb, head)
    if hv_nose:
        for p in extra:
            if p["name"].startswith("HV box"):
                p["x"] = [-420.0, -40.0]
    if key == "B-V":  # George 2026-12-11: HV box at the rear over the drive unit, radiator in the nose
        for p in extra:
            if p["name"].startswith("HV box"):
                p["name"], p["kg"] = "HV box, DC-DC, 12 V, pump (est.)", HV_LV_KG - RAD_KG
        extra.append(box("radiator + fan, nose (est.)", "chassis", *RAD_BOX, RAD_KG, "#3498db"))
        cb, aip = CRASH_BOX["box"], CRASH_BOX["aip"]
        extra.append(box(f"crash box: {cb['core']} honeycomb, pre-crushed (crash_box.py)", "crash", *cb["x"], *cb["y"], *cb["z"], cb["kg"], "#f1c40f"))
        extra.append(box(f"anti-intrusion plate: {aip['build']}", "crash", *aip["x"], *aip["y"], *aip["z"], aip["kg"], "#7f8c8d"))
    allp = common(wb, extra) + parts
    car = [p for p in allp if p["group"] != "driver"]
    def cg(ps):
        m = sum(p["kg"] for p in ps)
        c = [sum(p["kg"] * (p[a][0] + p[a][1]) / 2 for p in ps) / m for a in ("x", "y", "z")]
        return m, c
    m_car, c_car = cg(car)
    m_all, c_all = cg(allp)
    bat = [p for p in allp if p["group"] == "battery"]
    m_b, c_b = cg(bat)
    lo, hi = extent(allp, "x")
    rear_pct = c_all[0] / wb * 100
    lifts = sorted({p["lift"] for p in bat})
    frame = next(p for p in allp if p["name"].startswith("frame"))
    return dict(
        key=key, title=title, wheelbase=round(wb), length=round(hi - lo + 60), width=round(max(width, TRACK_R + TIRE_W)),
        body_width=round(width), car_kg=round(m_car), with_driver_kg=round(m_all),
        front_pct=round(100 - rear_pct), rear_pct=round(rear_pct), cg_z=round(c_all[2]), cg_z_car=round(c_car[2]),
        battery_cg_z=round(c_b[2]), frame_kg=frame["kg"], lift=lifts,
        side_zone="battery" if key in ("A", "C") else "frame + air",
        battery_kg=round(m_b), **dinfo,
        parts=allp,
    )


def main():
    res = [stats(*f()) for f in (layout_A, layout_B, layout_C)]
    res += [stats(*layout_B_volt()), stats(*layout_B_volt(True), hv_nose=True)]
    print(f"{'':26s}" + "".join(f"{r['key']:>14s}" for r in res))
    rows = [
        ("wheelbase, mm", "wheelbase"), ("length (est.), mm", "length"), ("frame/body width, mm", "body_width"),
        ("car mass (est.), kg", "car_kg"), ("with 100 kg driver, kg", "with_driver_kg"),
        ("front % (with driver)", "front_pct"), ("CG height w/ driver, mm", "cg_z"), ("battery CG height, mm", "battery_cg_z"),
        ("legs up, deg", "leg_deg"), ("leg-crossmember gap, mm", "leg_clear"), ("hip x, mm", "hip_x"),
        ("main hoop x, mm", "hoop_x"), ("helmet top z, mm", "head_top"), ("battery, kg", "battery_kg"), ("frame placeholder, kg", "frame_kg"),
    ]
    for label, k in rows:
        print(f"{label:26s}" + "".join(f"{r[k]:>14}" for r in res))
    for r in res:
        print(f"{r['key']}: modules lift out: {'; '.join(r['lift'])}")
    out = Path(__file__).parent / "out" / "single-layouts.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
