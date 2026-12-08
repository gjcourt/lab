"""Toy car garage (02-016): parametric model, drawings and cut list.

A low plywood garage for under a window: two levels of big-toy bays at the bottom, two tiered
levels for medium cars, and a Hot Wheels deck on top. Baltic birch carcass in dados, maple
banding and top lip. Dimensions in mm (inches in the outputs); materials are nominal Baltic
birch thicknesses (3/4" = 18 mm, 1/2" = 12 mm, 1/4" = 6 mm). Measure your sheets and set T18,
T12 and T6 to their real thickness before cutting.

Run: ~/.venvs/cadquery/bin/python garage.py
  -> out/garage-views.png, out/garage-elevations.png, out/garage.step, out/cut-list.md
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent / "out"
IN = 25.4

# Materials (nominal; measure yours)
T18, T12, T6 = 18.0, 12.0, 6.0  # Baltic birch 3/4", 1/2", 1/4"
BAND = 6.0  # maple banding on front plywood edges
DADO = 6.0  # dado depth in the 18 mm sides (1/3 of the thickness)
DIV_DADO = 3.0  # stopped dados in the decks for the 12 mm dividers
RABBET_W = 8.0  # back rabbet width in the sides (back is 6 mm, 2 mm proud for scribing)

# Overall
W = 30 * IN  # 762: George, 2026-12-07 "about 2-2.5' wide"
D = 18 * IN  # 457: the big toys are 16.7" long and park nose-out
LIP = 19.0  # maple lip on the top's back and sides, so cars don't fall behind

# The toys (George, 2026-12-07)
BIG = (6.9 * IN, 16.7 * IN, 8.0 * IN)  # w, l, h: 6 of these
MED = (75.0, 150.0, 2 * IN)  # "about iPhone length/width, 2 in high": 10-15
HW = (32.0, 75.0, 30.0)  # Hot Wheels (1:64): 20-30

# Levels (clear heights between deck surfaces)
BIG_H = 220.0  # big toy 203 tall + room to slide in and out
MED_H = 105.0  # medium car 51 on an 18 mm step + room for a hand
STEP = T18  # back row of each medium level sits one 3/4" panel higher (tiered rows)
STEP_D = 220.0  # depth of the raised back row
BIG_BAYS = 3
MED_LANES = 8
HW_LANES = 17
LANE_STRIP_H = 12.0  # 6 mm lane strips on the medium decks
HW_STRIP_H = 10.0
HW_ROAD = 85.0  # open road along the front of the top deck

INNER_W = W - 2 * T18
DECK_L = INNER_W + 2 * DADO  # decks run into the side dados
DECK_D = D - RABBET_W - BAND  # plywood depth; maple band in front, back panel behind


@dataclass
class Part:
    name: str
    material: str  # "BB 3/4", "BB 1/2", "BB 1/4", "maple"
    box: tuple[float, float, float, float, float, float]  # x0, x1, y0, y1, z0, z1
    cut: tuple[float, float] | None = None  # cut size (length, width) if different from the box
    color: str = "#d9b98c"
    model_only: bool = False  # the toys

    @property
    def solid(self) -> cq.Solid:
        x0, x1, y0, y1, z0, z1 = self.box
        return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def levels() -> list[tuple[str, float, float]]:
    """(name, floor z, clear height) from the bottom up; each level's floor is a deck's top."""
    out, z = [], T18
    for name, h in (("big 1", BIG_H), ("big 2", BIG_H), ("medium 1", MED_H), ("medium 2", MED_H)):
        out.append((name, z, h))
        z += h + T18
    return out


def height() -> float:
    lv = levels()
    return lv[-1][1] + lv[-1][2] + T18  # top deck surface


def build(show_toys: bool = True) -> list[Part]:
    H = height()
    P: list[Part] = []
    ply, ply12, ply6, maple = "#e3c79b", "#d8b27a", "#c9a36b", "#f1dfc0"
    y_front, y_back = BAND, BAND + DECK_D
    # sides
    for i, x0 in enumerate((0.0, W - T18)):
        P.append(Part(f"side {'left' if i == 0 else 'right'}", "BB 3/4", (x0, x0 + T18, BAND, D, 0, H), cut=(H, D - BAND), color=ply))
        P.append(Part(f"side band {'left' if i == 0 else 'right'}", "maple", (x0, x0 + T18, 0, BAND, 0, H), cut=(H, T18), color=maple))
    # bottom, decks, top (dadoed into the sides)
    decks = [("bottom", 0.0)] + [(f"deck under {n}", z - T18) for n, z, _ in levels()[1:]] + [("top", H - T18)]
    for name, z in decks:
        P.append(Part(name, "BB 3/4", (T18, W - T18, y_front, y_back, z, z + T18), cut=(DECK_L, DECK_D), color=ply))
        P.append(Part(f"{name} band", "maple", (T18, W - T18, 0, BAND, z, z + T18), cut=(INNER_W, T18), color=maple))
    # back
    P.append(Part("back", "BB 1/4", (T18 - RABBET_W + 2, W - T18 + RABBET_W - 2, D - T6, D, 0, H), cut=(H, INNER_W + 2 * (RABBET_W - 2)), color=ply6))
    # big-toy bay dividers (12 mm, stopped dados top and bottom)
    bay = (INNER_W - (BIG_BAYS - 1) * T12) / BIG_BAYS
    for name, z, h in levels()[:2]:
        for k in range(1, BIG_BAYS):
            x = T18 + k * bay + (k - 1) * T12
            P.append(Part(f"divider, {name}", "BB 1/2", (x, x + T12, y_front, y_back, z, z + h), cut=(h + 2 * DIV_DADO, DECK_D), color=ply12))
    # medium levels: raised back row + lane strips
    pitch = (INNER_W + T6) / MED_LANES
    for name, z, h in levels()[2:]:
        ys = y_back - STEP_D
        P.append(Part(f"step, {name}", "BB 3/4", (T18, W - T18, ys, y_back, z, z + STEP), cut=(INNER_W, STEP_D), color=ply))
        for k in range(1, MED_LANES):
            x = T18 + k * pitch - T6
            P.append(Part(f"lane strip front, {name}", "BB 1/4", (x, x + T6, y_front + 20, ys, z, z + LANE_STRIP_H), cut=(ys - y_front - 20, LANE_STRIP_H), color=ply6))
            P.append(Part(f"lane strip back, {name}", "BB 1/4", (x, x + T6, ys + 10, y_back, z + STEP, z + STEP + LANE_STRIP_H), cut=(STEP_D - 10, LANE_STRIP_H), color=ply6))
    # Hot Wheels deck: lanes behind an open road, maple lip on back and sides
    hp = (INNER_W + T6) / HW_LANES
    y0 = y_front + HW_ROAD
    for k in range(1, HW_LANES):
        x = T18 + k * hp - T6
        P.append(Part("lane strip, top", "BB 1/4", (x, x + T6, y0, y_back, H, H + HW_STRIP_H), cut=(y_back - y0, HW_STRIP_H), color=ply6))
    P.append(Part("top lip, back", "maple", (0, W, D - LIP, D, H, H + LIP), cut=(W, LIP), color=maple))
    for x0 in (0.0, W - LIP):
        P.append(Part("top lip, side", "maple", (x0, x0 + LIP, 0, D - LIP, H, H + LIP), cut=(D - LIP, LIP), color=maple))
    if show_toys:
        toy = "#5b8def"
        for name, z, h in levels()[:2]:
            for k in range(BIG_BAYS):
                cx = T18 + k * (bay + T12) + bay / 2
                P.append(Part("big toy", "", (cx - BIG[0] / 2, cx + BIG[0] / 2, 30, 30 + BIG[1], z, z + BIG[2]), color=toy, model_only=True))
        for name, z, h in levels()[2:]:
            for k in range(MED_LANES):
                cx = T18 + k * pitch + (pitch - T6) / 2
                P.append(Part("medium car", "", (cx - MED[0] / 2, cx + MED[0] / 2, 40, 40 + MED[1], z, z + MED[2]), color="#e07b39", model_only=True))
                yb = y_back - STEP_D + 30
                P.append(Part("medium car", "", (cx - MED[0] / 2, cx + MED[0] / 2, yb, yb + MED[1], z + STEP, z + STEP + MED[2]), color="#e07b39", model_only=True))
        for k in range(HW_LANES):
            cx = T18 + k * hp + (hp - T6) / 2
            for r in range(4):
                yy = y0 + 8 + r * (HW[1] + 10)
                if yy + HW[1] < y_back:
                    P.append(Part("Hot Wheels car", "", (cx - HW[0] / 2, cx + HW[0] / 2, yy, yy + HW[1], H, H + HW[2]), color="#c0392b", model_only=True))
    return P


def capacity() -> dict[str, int]:
    hw_rows = int((BAND + DECK_D - (BAND + HW_ROAD) - 8) // (HW[1] + 10))
    return {"big": 2 * BIG_BAYS, "medium": 2 * 2 * MED_LANES, "Hot Wheels": HW_LANES * hw_rows}


def fmt_in(mm: float) -> str:
    """Nearest 1/16 inch, as woodworkers write it."""
    s = round(mm / IN * 16)
    whole, frac = divmod(s, 16)
    if frac == 0:
        return f'{whole}"'
    from math import gcd

    g = gcd(frac, 16)
    return f'{whole} {frac // g}/{16 // g}"' if whole else f'{frac // g}/{16 // g}"'


def cut_list(parts: list[Part]) -> str:
    rows: dict[tuple[str, str, float, float, float], int] = {}
    for p in parts:
        if p.model_only:
            continue
        x0, x1, y0, y1, z0, z1 = p.box
        dims = sorted((x1 - x0, y1 - y0, z1 - z0), reverse=True)
        L, Wd = p.cut if p.cut else (dims[0], dims[1])
        t = {"BB 3/4": T18, "BB 1/2": T12, "BB 1/4": T6}.get(p.material, min(dims))
        base = p.name.split(",")[0].replace(" left", "").replace(" right", "")
        key = (p.material, base, round(L, 1), round(Wd, 1), round(t, 1))
        rows[key] = rows.get(key, 0) + 1
    out = ["| Material | Part | Qty | Length | Width | Thick | Length (mm) | Width (mm) |", "|---|---|---|---|---|---|---|---|"]
    area: dict[str, float] = {}
    for (mat, name, L, Wd, t), q in sorted(rows.items()):
        out.append(f"| {mat} | {name} | {q} | {fmt_in(L)} | {fmt_in(Wd)} | {fmt_in(t)} | {L:.0f} | {Wd:.0f} |")
        area[mat] = area.get(mat, 0) + q * L * Wd / 1e6
    out.append("")
    out.append("Plywood area (no kerf or waste): " + ", ".join(f"{m} {a:.2f} m² ({a / 2.3226:.2f} of a 5x5 ft sheet)" for m, a in sorted(area.items()) if m.startswith("BB")))
    return "\n".join(out)


def render_views(parts: list[Part], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    fig = plt.figure(figsize=(14, 7))
    for i, (title, elev, azim) in enumerate((("Front, with toys", 18, -62), ("Front, empty", 22, -118))):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d")
        for p in parts:
            if p.model_only and i == 1:
                continue
            verts, tris = p.solid.tessellate(1.0, 0.5)
            pts = [(v.x, v.y, v.z) for v in verts]
            ax.add_collection3d(Poly3DCollection([[pts[a], pts[b], pts[c]] for a, b, c in tris], facecolor=p.color, edgecolor=(0, 0, 0, 0.25), linewidth=0.2, alpha=1.0))
        ax.set_xlim(0, W)
        ax.set_ylim(0, D)
        ax.set_zlim(0, height() + LIP)
        ax.set_box_aspect((W, D, height() + LIP), zoom=1.1)
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title)
        ax.set_axis_off()
    c = capacity()
    fig.suptitle(f'02-016 toy garage: {fmt_in(W)} W x {fmt_in(D)} D x {fmt_in(height() + LIP)} H; parks {c["big"]} big, {c["medium"]} medium, {c["Hot Wheels"]} Hot Wheels', fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def render_elevations(parts: list[Part], path: Path) -> None:
    """Front elevation and a side section through a medium/big bay, with level dimensions."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    H = height()
    fig, (af, asd) = plt.subplots(1, 2, figsize=(15, 8), gridspec_kw={"width_ratios": [W, D * 1.35]})
    for ax, (ia, ib), title in ((af, (0, 4), "Front elevation (toys shown)"), (asd, (2, 4), f"Section at x = {W / 2 / IN:.0f}\" (centre), front at left")):
        for p in parts:
            x0, x1, y0, y1, z0, z1 = p.box
            if ax is asd and not (x0 <= W / 2 + 40 <= x1 or (p.name.startswith(("side", "back", "top lip, side")) and x0 < 1)):
                if not p.name.startswith(("back", "top lip, back")):
                    continue
            if ax is af and p.name in ("back",):
                continue
            a0, a1 = (x0, x1) if ax is af else (y0, y1)
            ax.add_patch(Rectangle((a0, z0), a1 - a0, z1 - z0, facecolor=p.color, edgecolor="#333", linewidth=0.5, alpha=0.9 if not p.model_only else 0.55))
        ax.set_aspect("equal")
        ax.set_title(title)
        ax.set_xlim(-60, (W if ax is af else D) + 200)
        ax.set_ylim(-60, H + LIP + 60)
        ax.axis("off")
    # level dimensions on the front elevation
    xd = W + 40
    for name, z, h in levels():
        af.annotate("", (xd, z), (xd, z + h), arrowprops=dict(arrowstyle="<->", lw=0.8))
        af.text(xd + 10, z + h / 2, f"{name}\n{fmt_in(h)} clear", va="center", fontsize=8)
    af.annotate("", (0, -35), (W, -35), arrowprops=dict(arrowstyle="<->", lw=0.8))
    af.text(W / 2, -55, f"{fmt_in(W)}", ha="center", va="top", fontsize=9)
    af.annotate("", (-35, 0), (-35, H), arrowprops=dict(arrowstyle="<->", lw=0.8))
    af.text(-45, H / 2, f"{fmt_in(H)} to top deck\n{fmt_in(H + LIP)} to lip", ha="right", va="center", fontsize=9, rotation=90)
    asd.annotate("", (0, -35), (D, -35), arrowprops=dict(arrowstyle="<->", lw=0.8))
    asd.text(D / 2, -55, f"{fmt_in(D)}", ha="center", va="top", fontsize=9)
    asd.text(D + 20, levels()[2][1] + STEP + 10, f"back row raised {fmt_in(STEP)}\n(tiered)", fontsize=8)
    asd.text(D + 20, H + 5, f"Hot Wheels lanes behind\na {fmt_in(HW_ROAD)} road", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def render_viewer(parts: list[Part], path: Path) -> None:
    """Interactive three.js viewer: viewer-template.html with every part's box injected as JSON."""
    data = {
        "parts": [
            {"n": p.name, "m": p.material, "b": [round(v, 1) for v in p.box], "c": p.color, "t": p.model_only}
            for p in parts
        ],
        "meta": {"W": W, "D": D, "H": height(), "levels": [(n, round(z, 1), round(h, 1)) for n, z, h in levels()]},
    }
    tpl = (Path(__file__).parent / "viewer-template.html").read_text()
    path.write_text(tpl.replace("__DATA__", json.dumps(data)))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    parts = build()
    build_parts = [p for p in parts if not p.model_only]
    asm = cq.Assembly(name="toy-garage")
    for i, p in enumerate(build_parts):
        asm.add(p.solid, name=f"{i:02d} {p.name}", color=cq.Color(p.color))
    asm.save(str(OUT / "garage.step"))
    render_views(parts, OUT / "garage-views.png")
    render_elevations(parts, OUT / "garage-elevations.png")
    render_viewer(parts, OUT / "garage-3d.html")
    c = capacity()
    H = height()
    head = [
        "# Toy garage cut list (generated by garage.py)",
        "",
        f"Overall {fmt_in(W)} W x {fmt_in(D)} D x {fmt_in(H)} to the top deck ({fmt_in(H + LIP)} to the top of the maple lip).",
        f"Parks {c['big']} big toys, {c['medium']} medium cars, {c['Hot Wheels']} Hot Wheels.",
        "",
        "Lengths for the decks include the two side dados; divider heights include their stopped dados.",
        "Lengths are cut sizes before any trimming: cut the bands and lips long and trim to fit.",
        "",
    ]
    (OUT / "cut-list.md").write_text("\n".join(head) + "\n" + cut_list(parts) + "\n")
    print("\n".join(head))
    print(cut_list(parts))
    for name, z, h in levels():
        print(f"{name:10s} floor at {fmt_in(z):>9s}, {fmt_in(h)} clear")


if __name__ == "__main__":
    main()
