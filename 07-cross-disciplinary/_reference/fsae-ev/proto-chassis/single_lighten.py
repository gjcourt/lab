"""Single-seat racer frame v5.2 (07-011, D22): weight-saving pass by removing tubes.

George, 2026-12-11: "let's do a full stress / weight saving pass".

Greedy: each round, try removing every remaining non-rule tube (role "other"; FSAE-required hoops,
braces, side impact, bulkhead, shoulder bar and the bulkhead's crash rails are kept), re-size the
frame from scratch for every case including the crash and buckling, and keep the removal that saves
the most mass while:
- every member stays at or under its allowable (stress and buckling) in every case;
- torsional stiffness stays >= KT_MIN, 3,500 N m/deg (George; above the old 1,500-3,000 target. The rigid
  joints overstate stiffness, so the margin is deliberate);
- no new clash with the driver, the pack, the drive unit or the HV box, and the pack still lifts out;
- no node drops below 3 tubes (nodes the design already has with 2 may stay at 2).
Also kept, because they do jobs the load cases don't model: the rear box, tail and battery bay rear bulkhead (rear impact on
the HV box and pack), the battery bay side walls (side impact on the pack), and the seat cross ties.
Stops when no removal passes. Writes out/single-lighten.json; single_frame.py reads its removals.

Run: ~/.venvs/cadquery/bin/python single_lighten.py
"""

from __future__ import annotations

import json
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

KT_MIN = 3500.0  # George, 2026-12-11: "target torsional stiffness above 3500"
OUT = Path(__file__).parent / "out" / "single-lighten.json"


def spec(t):
    return f"{t[0]}|{t[1]}|{t[2]}"


def evaluate(removed):
    import single_frame as sf
    sf.VARIANT = {"remove": list(removed)}
    out = sf.size()
    ck = sf.checks(out)
    deg = Counter()
    for a, b in out["members"]:
        deg[a] += 1
        deg[b] += 1
    names = {v: k for k, v in out["idx"].items()}
    return dict(removed=list(removed), mass=out["mass"], kt=out["kt"], max_util=max(out["util"].values()),
                clash=len(ck["clash"]), lift=len(ck["lift_hits"]), deg={names[k]: v for k, v in deg.items()},
                members=len(out["members"]))


PROTECT_PREFIX = ("tail", "rn_", "rk_", "K", "L", "N")  # rear impact zone around the HV box and drive unit
PROTECT = {"bm_lo|bm_sis|side", "bm_sis|bm_hi|side", "bb_lo|bb_sis|side", "bb_sis|bb_hi|side", "mh_lo|bm_sis|side",
           "bm_sis|bb_lo|side", "mh_sis|bm_hi|side", "bm_hi|bb_sis|side", "mh_sh|bm_hi|side", "bm_hi|bb_hi|side",
           "mh_lo|bm_lo|side", "bm_lo|bb_lo|side",  # battery bay side walls
           "s_lo|s_lo|cross", "mh_lo|mh_lo|cross",  # seat mounts
           "s_lo|mh_lo|x", "fh_lo|s_lo|x",  # cockpit floor X: kept (George, 2026-12-11)
           "bb_lo|bb_hi|x", "bb_lo|bb_lo|cross", "bb_sis|bb_sis|cross", "bb_hi|bb_hi|cross",
           "bb_c|bb_c|cross", "du_f|du_f|cross",  # battery bay rear bulkhead: the pack's rear-impact wall
           "bm_lo|bm_lo|cross"}  # battery bay floor crossmember under the pack: George, 2026-12-11 (replaced the diagonal)


def protected(c):
    a, b, _ = c.split("|")
    return c in PROTECT or any(n.startswith(PROTECT_PREFIX) for n in (a, b))


def degree_ok(r, base):
    return all(v >= min(3, base["deg"].get(k, 0)) for k, v in r["deg"].items()) and set(r["deg"]) == set(base["deg"])


def main():
    import single_frame as sf
    sf.VARIANT = {}
    _, M = sf.geometry()
    cands = [spec(t) for t in M if t[3] == "other" and not protected(spec(t))]
    base = evaluate([])
    print(f"start: {base['mass']:.1f} kg tube, {base['kt']:.0f} N m/deg, {base['members']} members, "
          f"{base['clash']} clashes; {len(cands)} candidate tube groups")
    removed, history, cur = [], [base], base
    with ProcessPoolExecutor() as pool:
        while True:
            t0 = time.time()
            trials = [c for c in cands if c not in removed]
            res = list(pool.map(evaluate, [removed + [c] for c in trials]))
            ok = [r for r in res if r["max_util"] <= 1.0 + 1e-6 and r["kt"] >= KT_MIN and r["clash"] <= base["clash"]
                  and r["lift"] == 0 and degree_ok(r, base) and r["mass"] < cur["mass"] - 0.05]
            if not ok:
                print(f"no removal passes ({time.time() - t0:.0f} s)")
                break
            best = min(ok, key=lambda r: r["mass"])
            removed = best["removed"]
            print(f"- {removed[-1]:32s} {best['mass']:.1f} kg ({best['mass'] - cur['mass']:+.1f}), "
                  f"{best['kt']:.0f} N m/deg, util {best['max_util']:.2f} ({time.time() - t0:.0f} s)")
            cur = best
            history.append(best)
    for h in history:
        h.pop("deg", None)
    OUT.write_text(json.dumps(dict(kt_min=KT_MIN, removed=removed, history=history), indent=1))
    print(f"removed {len(removed)} tube groups: {base['mass']:.1f} -> {cur['mass']:.1f} kg of tube; wrote {OUT.name}")


if __name__ == "__main__":
    main()
