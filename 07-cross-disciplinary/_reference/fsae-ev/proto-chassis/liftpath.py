"""Each battery module's straight-up lift path (its footprint swept 450 mm up) vs every other part and frame tube (D21).

Run from proto-chassis/: ~/.venvs/cadquery/bin/python liftpath.py
"""
import sys
sys.path.insert(0, '.')
import numpy as np, cadquery as cq
import road_layout as r, road_frame as rfm
parts = r.build()
mods = [p for p in parts if p.name.startswith("module")]
others = [p for p in parts if not p.name.startswith(("module", "body outline", "frame", "interior", "misc"))]
n, M = rfm.geometry()
xyz, idx, mem = rfm.expand(n, M)
names = {i: k for k, i in idx.items()}
for m in mods:
    b = m.solid.BoundingBox()
    col = cq.Solid.makeBox(b.xlen, b.ylen, 450, cq.Vector(b.xmin, b.ymin, b.zmax))
    hits = []
    for o in others:
        try:
            v = col.intersect(o.solid).Volume()
        except Exception:
            v = -1
        if v > 1:
            hits.append(o.name[:50])
    for i, j in mem:
        p, q = xyz[i], xyz[j]
        for s in np.linspace(0, 1, 60):
            x = p + (q - p) * s
            if b.xmin + 5 < x[0] < b.xmax - 5 and b.ymin + 5 < x[1] < b.ymax - 5 and b.zmax < x[2] < b.zmax + 450:
                hits.append(f"tube {names[i]}-{names[j]}"); break
    print(f"{m.name:28s} x {b.xmin:5.0f}-{b.xmax:5.0f}  {'CLEAR' if not hits else 'BLOCKED: ' + '; '.join(sorted(set(hits)))}")
