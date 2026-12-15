"""Single-seat racer (07-011, D22): frontal crash box (impact attenuator) and anti-intrusion plate.

George, 2026-12-11: "Let's do the crash box."

Criteria (FSAE as the reference, at this car's mass; first-order, not a validation):
- the FSAE attenuator test speed, 7 m/s, at the car's mass with driver (709 kg): 17.4 kJ;
- mean deceleration <= 20 g (the FSAE limit), aimed lower so the frame isn't sized by the box;
- crush stroke at <= 70 % of the block length (Plascore quotes a 70 % minimum stroke for crush core);
- the box fits ahead of the front bulkhead (600 mm wide, 360-700 mm high) and under the nose radiator
  (bottom z 640), and is at least the FSAE minimum 200 x 200 x 100 mm (as recalled);
- the frame behind it is designed for the box's worst-case force: mean x 1.15 for crush-strength
  scatter (density is +/-10 %; Hexcel gives typical crush values only) x 1.10 for what is left of the
  initial peak after pre-crushing (est.).

Honeycomb: Hexcel HexWeb CR III 5052, crush strength, typical values (data sheet DS 2100, 2017,
tested at 0.625 in thick). Pre-crushed blocks remove the initial peak; Plascore and Hexcel both
pre-crush to order.

Run: python3 crash_box.py   (writes out/crash-box.json; single_frame.py and single_layouts.py read it)
"""

from __future__ import annotations

import json
import math
from pathlib import Path

G = 9.81
PSI = 0.006894757  # MPa per psi
M_CAR, V = 720.0, 7.0  # kg with driver (layout B-V with the crash box and plate: 717, rounded up), m/s (FSAE test speed)
G_LIMIT, G_AIM = 20.0, (12.0, 15.0)
STROKE_EFF = 0.70
SCATTER, PEAK = 1.15, 1.10

# Hexcel HexWeb CR III 5052: (cell in, density pcf) -> crush strength psi, typical
HEXCEL_5052_CRUSH = {
    ("1/8", 3.1): 130, ("1/8", 4.5): 260, ("1/8", 6.1): 450, ("5/32", 2.6): 90, ("5/32", 3.8): 185,
    ("5/32", 5.3): 340, ("3/16", 2.0): 60, ("3/16", 3.1): 130, ("3/16", 4.4): 250, ("1/4", 1.6): 40,
    ("1/4", 2.3): 75, ("1/4", 3.4): 150, ("1/4", 4.3): 230, ("3/8", 1.6): 40, ("3/8", 2.3): 75,
    ("3/8", 3.0): 120, ("3/8", 3.7): 180,
}

# Packaging (mm; x rearward from the front axle, as single_frame.py)
X_BH = -440.0  # front bulkhead tube centreline; moved 140 mm forward 2026-12-13 for the master cylinders (cockpit.py, George). Keep equal to single_frame.py X_BH.
BH_HALF_W, BH_Z = 300.0, (360.0, 700.0)
TUBE_R_MAX = 25.4  # largest bulkhead tube radius (50.8 mm OD)
BOX_W_MAX, BOX_Z = 600.0, (380.0, 630.0)  # under the radiator (bottom 640)

# Anti-intrusion plate: aluminium sandwich spanning across the car between the two bulkhead side posts
AIP_SKIN, AIP_CORE = 3.0, 60.0  # mm; 6061-T6 skins, HexWeb CR III 1/8-5052-8.1 core
SKIN_YIELD = 276.0  # MPa, 6061-T6 (typical handbook value)
CORE_SHEAR_MIN = 670 * PSI  # MPa, 1/8-5052-8.1, L direction, minimum (Hexcel DS 2100)
CORE_KG_M3 = 8.1 * 16.018
AL_KG_M3 = 2700.0


POST_TUBES = [(25.4, 1.65), (31.75, 2.41), (38.1, 2.41), (38.1, 3.05), (44.45, 3.05), (50.8, 3.05), (50.8, 4.0)]
POST_ALLOW = 305.0  # MPa, tube yield, as the frame's crash case


def section_modulus(d, t):
    return math.pi * (d**4 - (d - 2 * t) ** 4) / (32 * d)


def design():
    energy = 0.5 * M_CAR * V**2
    h = BOX_Z[1] - BOX_Z[0]
    cands = []
    for (cell, pcf), psi in HEXCEL_5052_CRUSH.items():
        s = psi * PSI
        for w in (300.0, 400.0, 500.0, BOX_W_MAX):
            f = s * w * h  # N (MPa x mm^2)
            g = f / (M_CAR * G)
            stroke = energy / f * 1000
            length = math.ceil(stroke / STROKE_EFF / 10) * 10
            cands.append(dict(core=f"{cell}-5052-{pcf}", crush_MPa=round(s, 3), w=w, h=h, force_kN=round(f / 1000, 1),
                              g_mean=round(g, 1), stroke_mm=round(stroke), length_mm=length,
                              kg=round(pcf * 16.018 * w * h * length / 1e9, 2)))
    ok = [c for c in cands if G_AIM[0] <= c["g_mean"] <= G_AIM[1] and c["w"] >= 200 and c["length_mm"] >= 200]
    # widest face first (steadier under an off-axis hit, loads the plate evenly), then shortest
    pick = sorted(ok, key=lambda c: (-c["w"], c["length_mm"]))[0]
    f_mean = pick["force_kN"] * 1000
    f_design = f_mean * SCATTER * PEAK

    # AIP: one-way sandwich beam, span = the bulkhead width (side post to side post), load over the full
    # span (box as wide as the bulkhead), effective width = the box height; skin stress and core shear
    span, b = 2 * BH_HALF_W, h
    M = f_design * span / 8  # N mm
    d = AIP_CORE + AIP_SKIN  # skin centroid spacing
    skin = M / (b * AIP_SKIN * d)
    shear = (f_design / 2) / (b * d)
    aip_area = 2 * BH_HALF_W * (BH_Z[1] - BH_Z[0])
    aip_kg = aip_area * (2 * AIP_SKIN * AL_KG_M3 + AIP_CORE * CORE_KG_M3) / 1e9 * 1.2  # +20 % closeouts, inserts

    # side posts: each takes half, as a line load over the box height, spans bh_lo-bh_mid-bh_hi (est. check)
    w_post = (f_design / 2) / h  # N/mm
    seg = max(500.0 - BH_Z[0], BH_Z[1] - 500.0)
    m_post = w_post * seg**2 / 8  # simply supported segment (conservative)
    post_tube = next(t for t in POST_TUBES if section_modulus(*t) * POST_ALLOW >= m_post)

    x_aip = (X_BH - TUBE_R_MAX - AIP_SKIN * 2 - AIP_CORE, X_BH - TUBE_R_MAX)
    x_box = (x_aip[0] - pick["length_mm"], x_aip[0])
    # where the box force enters the frame: each side post's three nodes, by tributary share of the box band
    z_lo, z_mid, z_hi = BH_Z[0], 500.0, BH_Z[1]
    s1 = (min(BOX_Z[1], z_mid) - BOX_Z[0]) / h
    c1 = (BOX_Z[0] + min(BOX_Z[1], z_mid)) / 2
    s2 = 1 - s1
    c2 = (max(BOX_Z[0], z_mid) + BOX_Z[1]) / 2
    share = {"bh_lo": s1 * (z_mid - c1) / (z_mid - z_lo),
             "bh_mid": s1 * (c1 - z_lo) / (z_mid - z_lo) + s2 * (z_hi - c2) / (z_hi - z_mid),
             "bh_hi": s2 * (c2 - z_mid) / (z_hi - z_mid)}
    return dict(
        energy_J=round(energy), mass_kg=M_CAR, v_ms=V, g_limit=G_LIMIT, stroke_eff=STROKE_EFF,
        box=dict(**pick, x=[round(v) for v in x_box], y=[-pick["w"] / 2, pick["w"] / 2], z=list(BOX_Z)),
        force_mean_N=round(f_mean), force_design_N=round(f_design), design_factors=dict(scatter=SCATTER, peak=PEAK),
        aip=dict(build=f"{AIP_SKIN:g} mm 6061-T6 skins on {AIP_CORE:g} mm 1/8-5052-8.1 core", x=[round(v) for v in x_aip],
                 y=[-BH_HALF_W, BH_HALF_W], z=list(BH_Z), kg=round(aip_kg, 1), skin_MPa=round(skin), skin_allow_MPa=SKIN_YIELD,
                 core_shear_MPa=round(shear, 2), core_shear_min_MPa=round(CORE_SHEAR_MIN, 2)),
        post=dict(line_N_per_mm=round(w_post), moment_Nmm=round(m_post), tube=list(post_tube),
                  stress_MPa=round(m_post / section_modulus(*post_tube))),
        share=share,
        candidates=sorted(ok, key=lambda c: (-c["w"], c["length_mm"]))[:8],
    )


def main():
    d = design()
    b, a = d["box"], d["aip"]
    print(f"energy {d['energy_J'] / 1000:.1f} kJ ({d['mass_kg']:.0f} kg at {d['v_ms']} m/s)")
    print(f"box: {b['core']} honeycomb (crush {b['crush_MPa']} MPa typ), {b['w']:.0f} x {b['h']:.0f} face, {b['length_mm']} mm long, "
          f"{b['kg']} kg; mean {b['force_kN']} kN = {b['g_mean']} g; stroke {b['stroke_mm']} mm")
    print(f"frame design load {d['force_design_N'] / 1000:.0f} kN (x{SCATTER} scatter x{PEAK} residual peak)")
    print(f"AIP: {a['build']}, ~{a['kg']} kg; skins {a['skin_MPa']} MPa (yield {a['skin_allow_MPa']}), "
          f"core shear {a['core_shear_MPa']} MPa (min {a['core_shear_min_MPa']})")
    print(f"side posts: {d['post']['line_N_per_mm']} N/mm, segment moment {d['post']['moment_Nmm'] / 1e6:.2f} kN m -> "
          f"{d['post']['tube'][0]} x {d['post']['tube'][1]} tube at {d['post']['stress_MPa']} MPa")
    print("node shares per side:", {k: round(v, 3) for k, v in d["share"].items()})
    print("other candidates:", [(c["core"], c["w"], c["g_mean"], c["length_mm"]) for c in d["candidates"][1:6]])
    (Path(__file__).parent / "out" / "crash-box.json").write_text(json.dumps(d, indent=1))
    print("wrote out/crash-box.json")


if __name__ == "__main__":
    main()
