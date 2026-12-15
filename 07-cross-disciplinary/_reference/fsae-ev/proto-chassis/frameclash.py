"""Road frame tubes, at their crash-sized diameters, against every layout part (07-011, D21).

Sizes the frame with crash.py's rule (K_PEAK / SY_CRASH from the environment, default 1.5x / 305 MPa),
builds each member as a round tube of that diameter, and reports each intersection with a layout
part (occupants, seats, battery, drivetrain, cabin systems...) above 1 cm3. Tubes that only touch
the part they're meant to mount count too; read the list, don't just count it.

Run from proto-chassis/: K_PEAK=1.2 SY_CRASH=387 ~/.venvs/cadquery/bin/python frameclash.py
"""

from __future__ import annotations

import sys

import cadquery as cq
import numpy as np

import crash as cr
import road_frame as rfm
import road_layout as r

SKIP = ("frame", "body outline", "interior", "misc")


def main() -> None:
    sizes, *_ = cr.size_for_crash()
    n, M = rfm.geometry()
    xyz, idx, members = rfm.expand(n, M)
    names = {i: k for k, i in idx.items()}
    parts = [p for p in r.build() if not p.name.startswith(SKIP)]
    boxes = [(p, p.solid.BoundingBox()) for p in parts]
    hits = []
    for m, (i, j) in enumerate(members):
        p, q = np.array(xyz[i]), np.array(xyz[j])
        d = sizes[m][0]
        L = float(np.linalg.norm(q - p))
        if L < 1:
            continue
        t = cq.Solid.makeCylinder(d / 2, L, cq.Vector(*p), cq.Vector(*((q - p) / L)))
        tb = t.BoundingBox()
        for part, bb in boxes:
            if tb.xmax < bb.xmin or bb.xmax < tb.xmin or tb.ymax < bb.ymin or bb.ymax < tb.ymin or tb.zmax < bb.zmin or bb.zmax < tb.zmin:
                continue
            v = t.intersect(part.solid).Volume()
            if v > 1000:
                hits.append((v, f"{names.get(i, i)}-{names.get(j, j)}", d, part.name))
    for v, mem, d, name in sorted(hits, key=lambda h: -h[0]):
        print(f"{v / 1000:7.0f} cm3  {mem:24s} {d:6.1f} mm  x {name[:70]}")
    print(f"{len(hits)} tube/part intersections over 1 cm3", file=sys.stderr)


if __name__ == "__main__":
    main()
