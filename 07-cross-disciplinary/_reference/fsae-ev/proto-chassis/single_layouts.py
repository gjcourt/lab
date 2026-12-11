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

# Driver: 6'2" (1880 mm), 100 kg, FSAE-style reclined seating (drafts 0-3: 28 deg back angle).
# Simplified envelope; the drafts' kinematic driver model replaces this once a layout is picked.
DRIVER_KG = 100.0
HEEL_X = 150.0  # heels just behind the front axle, as in drafts 0-3
HEEL_TO_HIP = 950.0  # legs out, knees slightly raised (est. for 1880 mm)
HIP_TO_BULKHEAD = 260.0  # hip to the seat-back bulkhead (reclined back, est.)
SIT_H = 0.52 * 1880 * math.cos(math.radians(28))  # seat surface to head top, reclined
COCKPIT_HALF = 300.0  # cockpit inner half-width at the hips (FSAE template ~ +-275, est.)
FRAME_SIDE = 30.0  # side frame tube between cockpit and pods

# Common masses (est.): ND corners, wheels, steering, brakes; HV and LV parts; body panels.
ND_FRONT_KG = 60.0  # front subframe, arms, uprights, hubs, brakes, rack (est.)
ND_REAR_KG = 50.0  # rear subframe, arms, uprights, hubs, brakes (est.)
WHEEL_KG = 17.0  # 17" wheel + tire, each (est.)
HV_LV_KG = 45.0  # BMS, HV box, contactors, charger inlet, DC-DC, 12 V battery, wiring, cooling (est.)
SEAT_KG = 12.0
BODY_KG_PER_M2 = 3.0  # fibreglass panels incl. mounts (est.)
TUBE_KG_PER_M = 1.6  # heavier tube than drafts 0-3 (0.96) for ~3x the mass (placeholder)


def box(name, group, x0, x1, y0, y1, z0, z1, kg, color, lift=None):
    return dict(name=name, group=group, x=[x0, x1], y=[y0, y1], z=[z0, z1], kg=kg, color=color, lift=lift)


def driver(floor_z):
    """Driver envelope boxes from the seat floor height. Returns parts and the bulkhead x."""
    hip_x = HEEL_X + HEEL_TO_HIP
    seat_z = floor_z + 40
    head_top = seat_z + SIT_H
    parts = [
        box("driver legs (6'2\", est.)", "driver", HEEL_X - 60, hip_x - 150, -170, 170, seat_z + 20, seat_z + 260, DRIVER_KG * 0.32, "#f0b27a"),
        box("driver torso", "driver", hip_x - 300, hip_x + 160, -230, 230, seat_z, seat_z + 620, DRIVER_KG * 0.6, "#f0b27a"),
        box("driver head + helmet", "driver", hip_x - 310, hip_x - 50, -130, 130, head_top - 280, head_top, DRIVER_KG * 0.08, "#f5cba7"),
        box("seat", "chassis", hip_x - 280, hip_x + 200, -COCKPIT_HALF + 20, COCKPIT_HALF - 20, seat_z - 15, seat_z + 10, SEAT_KG, "#7f8c8d"),
    ]
    return parts, hip_x + HIP_TO_BULKHEAD, head_top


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
        box("ND front subframe + suspension + brakes + rack (donor, est.)", "chassis", -250, 250, -560, 560, 120, 420, ND_FRONT_KG, "#2980b9"),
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
    hv = box("HV box, BMS, DC-DC, 12 V, cooling (est.)", "chassis", wb - 120, wb + 260, -250, 250, 470, 600, HV_LV_KG, "#8e44ad")
    return [frame, hoop, body, hv], 2 * half


def parts_bulkhead(parts):
    return max(p["x"][1] for p in parts if p["group"] == "driver") + 100


def layout_A():
    """Side pods: 8 per side, flat, long side along the car, 2 long x 1 across x 4 high."""
    drv, bulk, head = driver(FLOOR + TRAY)
    y_in = COCKPIT_HALF + FRAME_SIDE + TRAY
    x0 = R + 70  # pods start behind the front tyre
    mods = []
    for s in (1, -1):
        y0 = y_in if s > 0 else -y_in - MOD_W
        mods += modules_grid("side-pod", x0, y0, FLOOR + TRAY, 2, 1, 4, True, "yes, straight up once the pod top is off")
    pod_end = x0 + 2 * MOD_L + GAP + TRAY
    wb = max(pod_end + R + 70, bulk + 40 + SDU_AHEAD)
    return "A", "Side pods", drv + mods, wb, head, bulk


def layout_B():
    """Behind the driver: modules flat with the long side across the car, 2 across x 2 rows x 4 high."""
    drv, bulk, head = driver(FLOOR + TRAY)
    x0 = bulk + 30
    mods = modules_grid("rear-block", x0, -(MOD_L + GAP / 2), FLOOR + TRAY, 2, 2, 4, False, "yes, straight up with the rear deck off")
    block_end = x0 + 2 * MOD_W + GAP + TRAY
    wb = max(block_end + 40 + SDU_AHEAD, block_end + R + 60)  # drive unit behind; block also clears the rear tyres
    return "B", "Behind the driver", drv + mods, wb, head, bulk


def layout_C():
    """Floor + pods: 4 flat under the driver (2 long x 2 across), 6 per side in pods 2 long x 3 high."""
    floor_top = FLOOR + TRAY + MOD_T + 10
    drv, bulk, head = driver(floor_top)
    hip_x = HEEL_X + HEEL_TO_HIP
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
    return "C", "Under the driver + pods", drv + under + mods, wb, head, bulk


# --- Chevy Volt gen 2 pack (D22, George 2026-12-11: "Volt that we just researched") -------------
# 96s2p LG Chem 26 Ah cells (52 Ah), ~355 V nominal, 18.4 kWh, 183 kg with its case (TU Delft).
# The OEM pack is a ~1.6 m T. Assumption, unverified: its (probably three) sections can be re-boxed
# into one block behind the driver. Block size is an estimate from the OEM envelope
# (63 x 15.75 x 11.8 in tunnel + 35.4 in rear T, secondary source).
VOLT_KG = 183.0
VOLT_BLOCK = (520.0, 1000.0, 460.0)  # x, y, z (est.)


def layout_B_volt(hv_nose=False):
    """B with the Volt pack re-boxed behind the driver."""
    drv, bulk, head = driver(FLOOR + TRAY)
    x0 = bulk + 30
    bx, by, bz = VOLT_BLOCK
    pack = [box("Chevy Volt gen 2 pack, re-boxed (183 kg; block size est.)", "battery", x0, x0 + bx, -by / 2, by / 2, FLOOR + TRAY, FLOOR + TRAY + bz, VOLT_KG, "#c0392b",
                "yes, as one block or by section once the rear deck is off (sections unconfirmed)")]
    block_end = x0 + bx + TRAY
    wb = max(block_end + 40 + SDU_AHEAD, block_end + R + 60)
    key, title = ("B-V2", "Behind, Volt, HV in nose") if hv_nose else ("B-V", "Behind the driver, Volt pack")
    return key, title, drv + pack, wb, head, bulk


def stats(key, title, parts, wb, head, bulk, hv_nose=False):
    extra, width = frame_and_body(title, parts, wb, head)
    if hv_nose:
        for p in extra:
            if p["name"].startswith("HV box"):
                p["x"] = [-420.0, -40.0]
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
        battery_kg=round(m_b),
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
        ("battery, kg", "battery_kg"), ("frame placeholder, kg", "frame_kg"),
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
