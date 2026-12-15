"""Seating study for the single seater (07-011): driver comfort against car height, drag, CG and lap time.

George (2026-12-14): optimise a little for comfort, keeping aero and performance in mind; a slightly
taller car is fine.

Sweeps three inputs of single_layouts.py's driver model and re-runs the B-V layout for each:
  - seat raise: the seat floor above today's (tray top, z 82)
  - legs up: the hip-to-ball-of-foot line above horizontal (today 20 deg); flatter legs need the hip
    further back or higher to clear the ND front crossmember
  - recline: the torso from vertical (today 28 deg)

Comfort, as recalled from seating ergonomics (est., not checked against a source):
  - trunk-thigh (hip) angle = 90 + recline - legs-up. Below ~95 deg the hips are folded and the
    thighs press toward the stomach; ~100-115 deg is the usual comfortable band for car seats.
  - flatter legs: less blood pooling and easier pedal modulation.
  - recline above ~30 deg strains the neck to see ahead.

Performance: the layout gives wheelbase, length, mass and CG height. The head rising raises the
main hoop, the helmet fairing and the cockpit sides: drag area grows by Cd_BLUFF * W_HEAD * rise
(est.). lap_energy.py's lap gives lap time and energy with that drag area and mass. The lap model is
a point mass, so CG height shows up only as load transfer, reported, not turned into lap time.

Run: ~/.venvs/cadquery/bin/python seat_study.py   (writes out/seat-study.json)
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import lap_energy as le
import single_layouts as sl

HERE = Path(__file__).resolve().parent
CD_BLUFF, W_HEAD = 0.8, 0.45  # helmet + hoop + headrest fairing: drag coefficient and width, m (est.)
TRACK_M = 1.5  # m
HIP_OK = (100.0, 115.0)  # deg, comfortable trunk-thigh band (recalled, est.)

BASE_RAISE, BASE_LEG, BASE_RECLINE = sl.SEAT_RAISE, sl.LEG_DEG, sl.RECLINE
ORIG = (0.0, 20, 28)  # the seating before 2026-12-14, the comparison baseline


def run(raise_mm, leg_deg, recline_deg):
    sl.LEG_DEG, sl.RECLINE = leg_deg, math.radians(recline_deg)
    sl.SEAT_RAISE = raise_mm
    try:
        r = sl.stats(*sl.layout_B_volt())
    finally:
        sl.SEAT_RAISE, sl.LEG_DEG, sl.RECLINE = BASE_RAISE, BASE_LEG, BASE_RECLINE
    r.pop("parts")
    return r


def lap(cda, mass):
    keep = le.CDA, le.M
    le.CDA, le.M = cda, mass
    try:
        return le.lap()
    finally:
        le.CDA, le.M = keep


def main():
    base = run(*ORIG)
    base_lap = lap(le.CDA, le.M)
    rows = []
    for rz in (0, 25, 50, 75, 100, 125, 150):
        for leg in (12, 14, 16, 18, 20):
            for rec in (24, 26, 28, 30):
                r = run(rz, leg, rec)
                rise = (r["head_top"] - base["head_top"]) / 1000
                cda = le.CDA + CD_BLUFF * W_HEAD * max(rise, -0.05)
                mass = le.M + (r["with_driver_kg"] - base["with_driver_kg"])
                L = lap(cda, mass)
                hip = 90 + rec - leg
                rows.append(dict(seat_raise=rz, legs_up=leg, recline=rec, hip_angle=hip,
                                 hip_ok=HIP_OK[0] <= hip <= HIP_OK[1], wheelbase=r["wheelbase"], length=r["length"],
                                 head_top=r["head_top"], cg_z=r["cg_z"], mass=r["with_driver_kg"],
                                 cda=round(cda, 3), lap_dt=round(L["t"] - base_lap["t"], 2),
                                 kwh_lap_pct=round((L["e"] / base_lap["e"] - 1) * 100, 1),
                                 llt_pct=round(le.MU * r["cg_z"] / 1000 / TRACK_M * 100, 1)))
    b = next(x for x in rows if (x["seat_raise"], x["legs_up"], x["recline"]) == ORIG)
    print(f"before 2026-12-14: seat +0, legs {b['legs_up']} deg, recline {b['recline']} deg -> hip angle {b['hip_angle']} deg; "
          f"wheelbase {b['wheelbase']}, head top {b['head_top']}, CG {b['cg_z']} mm, {b['mass']} kg, "
          f"lap {base_lap['t']:.1f} s, {base_lap['e']:.3f} kWh/lap")
    print(f"{'seat':>5} {'legs':>4} {'recl':>4} {'hip':>4} {'wb':>5} {'len':>5} {'head':>5} {'CG':>4} {'kg':>4} "
          f"{'CdA':>5} {'lap s':>6} {'kWh %':>6} {'LLT %':>5}")
    for x in rows:
        if x["hip_ok"] and x["recline"] <= 28:
            print(f"{x['seat_raise']:>5} {x['legs_up']:>4} {x['recline']:>4} {x['hip_angle']:>4} {x['wheelbase']:>5} "
                  f"{x['length']:>5} {x['head_top']:>5} {x['cg_z']:>4} {x['mass']:>4} {x['cda']:>5} {x['lap_dt']:>+6.2f} "
                  f"{x['kwh_lap_pct']:>+6.1f} {x['llt_pct']:>5}")
    (HERE / "out" / "seat-study.json").write_text(json.dumps(dict(base=b, base_lap_s=round(base_lap["t"], 2), rows=rows), indent=1))
    print("wrote out/seat-study.json")


if __name__ == "__main__":
    main()
