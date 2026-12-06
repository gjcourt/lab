"""Greedy frame lightening for 07-011: try removing each optional member (not required by FS 2026
T 3 layouts or by a suspension pickup), re-size the frame, and keep the removal that saves the most
mass while every load case still passes and torsion stays >= TORSION_MIN. Repeat until none helps.

Run: ~/.venvs/cadquery/bin/python lighten.py
"""

from __future__ import annotations

import frame_fea as f

c = f.c
TORSION_MIN = 2500.0  # Nm/deg; spec §4 target band 1500-3000 (est.), keep margin
# Optional members: the harness-bay truss, redundant rocker-tower legs and some floor crosses.
# Not candidates: rule layouts (hoops, braces, bulkhead and supports, side impact, harness bar and
# its bracing), pickup triangulation, the rear box (it carries the motor, diff and chain loads,
# which are not modelled, and the torsion case cannot see stiffness behind the rear pickups), and
# the ff/fa floor crosses that carry the steering rack.
CAND_MEMBERS = [("mlc", "rll"), ("rc", "rll"), ("rc", "ra_lo"), ("rc", "mh_mid"), ("hb", "mh_lo"), ("rll", "rbr"),
                ("rll", "rlc"), ("mlc", "rlc"), ("rc", "rlc"), ("rkf", "fa_hi"), ("rkr", "rbr")]
CAND_CROSS = ["sm_lo", "fr_lo", "rlc"]  # fh_mid cross kept by hand (0.2 kg); revisit with the dash and steering-column mounts


def evaluate():
    f.SIZE.clear()
    f.size_frame()
    cs = f.run_cases(verbose=False)
    ok = all(v["weld"] <= f.SY_WELD and v["tube"] <= f.SY for k, v in cs.items() if not k.startswith("_"))
    return ok, cs["_mass"], cs["torsion"]["stiffness_Nm_deg"]


def main():
    ok, m0, t0 = evaluate()
    print(f"start: {m0:.1f} kg tube, torsion {t0:.0f} Nm/deg, all pass: {ok}")
    removed = []
    while True:
        best = None
        for kind, item in [("m", x) for x in CAND_MEMBERS if x in c.MEMBERS] + [("x", x) for x in CAND_CROSS if x in c.CROSS]:
            lst = c.MEMBERS if kind == "m" else c.CROSS
            i = lst.index(item)
            lst.pop(i)
            try:
                ok, m, t = evaluate()
            except Exception:
                ok, m, t = False, 1e9, 0
            lst.insert(i, item)
            print(f"  without {item}: {m:.1f} kg, torsion {t:.0f}, pass {ok}", flush=True)
            if ok and t >= TORSION_MIN and m < m0 - 0.2 and (best is None or m < best[2]):
                best = (kind, item, m, t)
        if best is None:
            break
        kind, item, m0, t0 = best
        (c.MEMBERS if kind == "m" else c.CROSS).remove(item)
        removed.append(item)
        print(f"REMOVE {item}: {m0:.1f} kg tube, torsion {t0:.0f}", flush=True)
    print(f"removed {removed}; final {m0:.1f} kg tube (+25% = {m0 * 1.25:.1f} kg), torsion {t0:.0f} Nm/deg")


if __name__ == "__main__":
    main()
