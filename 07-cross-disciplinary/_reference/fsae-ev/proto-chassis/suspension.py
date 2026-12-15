"""Suspension kinematics and pickup loads for 07-011 (double wishbone, pushrod, all four corners).

What it does:
  1. Tunes the inboard pickup heights, upper-arm inboard width and tie-rod / toe-link inner point
     so each axle meets the spec §5 targets: roll centre slightly above ground, camber
     compensation in roll, near-zero bump steer.
  2. Solves the corner's 3D kinematics (rigid upright held by two A-arms and a tie rod) through
     +-30 mm of wheel travel and +-20 mm of rack travel: camber, toe, roll centre, scrub,
     kingpin, caster, trail, Ackermann, pushrod motion ratio.
  3. Resolves contact-patch loads (bump, cornering, braking, drive) into axial forces in the six
     links of each corner, and the forces each inboard pickup puts into the frame.

Coordinates as chassis.py: x rearward from the front axle, y left, z up from the ground, mm.
Left-side corners; the right side mirrors. Upright geometry (ball joints, steering arm) is a
target for the outsourced or Pegasus upright (uprights-options.md), not a bought part.

Run: ~/.venvs/cadquery/bin/python suspension.py  (writes out/suspension.png)
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
from scipy.optimize import fsolve, minimize
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).parent))
import chassis as c  # noqa: E402

c.LAYOUT = "side_pods"
G = 9.81
R_LOADED = c.WHEEL_R - 8.0  # 20.5x7-13 under static load (est.)
TRAVEL = 30.0  # mm bump and droop checked
M_CAR = 438.0  # kg with the 6'2" driver, floor package (chassis.py)
CG_Z = 308.0
M_UNSPRUNG = 16.0  # kg per corner: tire, wheel, upright+hub, brake, half the links (chassis.py est.)
RIDE_HZ = {"front": 3.0, "rear": 3.2}  # FSAE-typical without big aero; rear a little stiffer
TIRE_RATE = 120.0  # N/mm, 20.5x7-13 slick at ~12 psi (est.)


@dataclass
class Corner:
    tag: str
    x: float  # axle station
    track: float
    camber0: float  # static camber, deg (negative = top in)
    lbj: np.ndarray  # lower ball joint
    ubj: np.ndarray  # upper ball joint
    tro: np.ndarray  # tie-rod (front) or toe-link (rear) outer
    lf: np.ndarray  # lower arm inboard, front leg
    lr: np.ndarray  # lower arm inboard, rear leg
    uf: np.ndarray
    ur: np.ndarray
    tri: np.ndarray  # tie-rod / toe-link inner
    push_o: np.ndarray  # pushrod on the lower arm, near the ball joint
    rocker: np.ndarray  # rocker pivot (pushrod inner end, approximated at the pivot)
    driven: bool = False
    extra: dict = field(default_factory=dict)

    @property
    def wc(self) -> np.ndarray:
        return np.array([self.x, self.track / 2, c.WHEEL_R])


def frame_y(x: float, lo: bool) -> float:
    return c.frame_y(x, lo)


def rail_z(x: float, lo: bool) -> float:
    """Height of the lower / upper side rail at station x (front: bulkhead to front hoop)."""
    n = c.nodes()
    a, b = (("bh_lo", "fh_lo") if lo else ("bh_hi", "fh_mid"))
    (xa, _, za), (xb, _, zb) = n[a], n[b]
    return za + (zb - za) * (x - xa) / (xb - xa)


P = lambda *v: np.array(v, float)  # noqa: E731

# Free parameters tuned per axle: inboard heights (lower, upper), upper inboard y-offset from the
# rail, tie-rod inner y and z.
FRONT_LEGS = (-200.0, 200.0, -200.0, 200.0)  # on the ff / fr frame nodes  # lower front, lower rear, upper front, upper rear
REAR_LEGS = (1680.0, 1950.0, 1680.0, 1950.0)  # on the ra_* and rb_* frame verticals
BRACKET = 15.0  # inboard rod-end centre outboard of the tube centre line


def front_corner(p) -> Corner:
    zl, zu, dyu, tyi, tzi = p
    x, t = 0.0, c.TRACK_F
    lbj, ubj = P(0, t / 2 - 60, 120), P(18, t / 2 - 82, 375)  # 5 deg KPI, 4 deg caster
    lf, lr, uf, ur = FRONT_LEGS
    return Corner(
        "front", x, t, -1.5, lbj, ubj,
        tro=P(-70, t / 2 - 55, 200),  # steering arm ahead of the axle, angled out for partial Ackermann
        lf=P(lf, frame_y(lf, True) + BRACKET, zl), lr=P(lr, frame_y(lr, True) + BRACKET, zl),
        uf=P(uf, frame_y(uf, False) + BRACKET + dyu, zu), ur=P(ur, frame_y(ur, False) + BRACKET + dyu, zu),
        tri=P(-70, tyi, tzi),
        push_o=P(10, t / 2 - 85, 160), rocker=P(*c.nodes()["rkf"]),
    )


def rear_corner(p) -> Corner:
    zl, zu, dyu, tyi, tzi = p
    x, t = c.WHEELBASE, c.TRACK_R
    n = c.nodes()
    lbj, ubj = P(x, t / 2 - 60, 140), P(x + 8, t / 2 - 81, 380)  # 5 deg KPI, ~2 deg caster
    lf, lr, uf, ur = REAR_LEGS
    yf, yr = n["ra_lo"][1], n["rb_lo"][1]
    return Corner(
        "rear", x, t, -1.0, lbj, ubj,
        tro=P(x + 70, t / 2 - 70, 200),  # toe link behind the axle
        lf=P(lf, yf + BRACKET, zl), lr=P(lr, yr + BRACKET, zl),
        uf=P(uf, yf + BRACKET + dyu, zu), ur=P(ur, yr + BRACKET + dyu, zu),
        tri=P(x + 70, tyi, tzi),
        push_o=P(x - 60, t / 2 - 85, 160), rocker=P(*n["rkr"]),
        driven=True,
    )


# ---------------------------------------------------------------- kinematics


def spin_axis0(cn: Corner) -> np.ndarray:
    g = math.radians(cn.camber0)
    return np.array([0.0, math.cos(g), -math.sin(g)])  # left wheel: negative camber -> +z


def pose(cn: Corner, q) -> tuple[np.ndarray, np.ndarray]:
    return Rotation.from_rotvec(q[:3]).as_matrix(), np.asarray(q[3:])


def move(cn: Corner, q, p) -> np.ndarray:
    R, t = pose(cn, q)
    return R @ (p - cn.wc) + cn.wc + t


def solve_corner(cn: Corner, dz: float, rack: float = 0.0, guess=None):
    """Upright pose for wheel-centre travel dz (bump +) and rack/toe-link inner shift in y."""
    L = {k: np.linalg.norm(a - b) for k, (a, b) in {
        "lf": (cn.lbj, cn.lf), "lr": (cn.lbj, cn.lr), "uf": (cn.ubj, cn.uf), "ur": (cn.ubj, cn.ur),
        "tr": (cn.tro, cn.tri)}.items()}
    tri = cn.tri + np.array([0, rack, 0])

    def f(q):
        lb, ub, to, w = (move(cn, q, p) for p in (cn.lbj, cn.ubj, cn.tro, cn.wc))
        return [np.linalg.norm(lb - cn.lf) - L["lf"], np.linalg.norm(lb - cn.lr) - L["lr"],
                np.linalg.norm(ub - cn.uf) - L["uf"], np.linalg.norm(ub - cn.ur) - L["ur"],
                np.linalg.norm(to - tri) - L["tr"], w[2] - (cn.wc[2] + dz)]

    q, info, ok, _ = fsolve(f, np.zeros(6) if guess is None else guess, full_output=True, xtol=1e-11)
    if ok != 1 or max(abs(v) for v in info["fvec"]) > 1e-6:
        raise RuntimeError(f"{cn.tag}: no solution at dz={dz}, rack={rack}")
    return q


def wheel_state(cn: Corner, q) -> dict:
    R, _ = pose(cn, q)
    a = R @ spin_axis0(cn)
    w = move(cn, q, cn.wc)
    down = np.array([0, 0, -1.0]) - a * (-a[2])
    cp = w + R_LOADED * down / np.linalg.norm(down)
    return {"camber": -math.degrees(math.asin(a[2])), "toe_in": -math.degrees(math.atan2(a[0], a[1])),
            "wc": w, "cp": cp, "lbj": move(cn, q, cn.lbj), "ubj": move(cn, q, cn.ubj)}


def lower_arm_point(cn: Corner, lbj_new: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Where point p on the lower arm goes when the arm rotates to put its ball joint at lbj_new."""
    ax = (cn.lr - cn.lf) / np.linalg.norm(cn.lr - cn.lf)

    def rel(v):
        v = v - cn.lf
        return v - ax * (v @ ax)

    a0, a1 = rel(cn.lbj), rel(lbj_new)
    ang = math.atan2(np.cross(a0, a1) @ ax, a0 @ a1)
    return Rotation.from_rotvec(ax * ang).apply(p - cn.lf) + cn.lf


def front_view_ic(cn: Corner, st: dict) -> np.ndarray:
    """Instant centre in the y-z plane at the axle station (arms' planes cut at x = axle)."""
    def line(fp, rp, bj):
        f = (bj[0] - fp[0]) / (rp[0] - fp[0])
        piv = fp + (rp - fp) * f
        return piv[1:], bj[1:]

    (p1, p2), (p3, p4) = line(cn.lf, cn.lr, st["lbj"]), line(cn.uf, cn.ur, st["ubj"])
    d1, d2 = p2 - p1, p4 - p3
    A = np.array([d1, -d2]).T
    if abs(np.linalg.det(A)) < 1e-9:
        return np.array([1e9, 0])
    s, _ = np.linalg.solve(A, p3 - p1)
    return p1 + d1 * s


def roll_centre(cn: Corner, roll_deg: float = 0.0) -> tuple[float, float]:
    """Roll centre (y, z) with the body rolled roll_deg (left side compresses)."""
    dz = cn.track / 2 * math.tan(math.radians(roll_deg))
    pts = []
    for side, d in ((1, dz), (-1, -dz)):
        st = wheel_state(cn, solve_corner(cn, d))
        ic = front_view_ic(cn, st)
        cp = st["cp"][1:]
        pts.append((side, cp, ic))
    lines = [(np.array([s * cp[0], cp[1]]), np.array([s * ic[0], ic[1]])) for s, cp, ic in pts]
    (a1, b1), (a2, b2) = lines
    d1, d2 = b1 - a1, b2 - a2
    s_, _ = np.linalg.solve(np.array([d1, -d2]).T, a2 - a1)
    rc = a1 + d1 * s_
    return float(rc[0]), float(rc[1])


def sweep(cn: Corner) -> dict:
    zs = np.linspace(-TRAVEL, TRAVEL, 13)
    res = {}
    for direction in (zs[zs >= 0], zs[zs < 0][::-1]):  # march outward from static
        q = None
        for z in direction:
            q = solve_corner(cn, z, guess=q)
            st = wheel_state(cn, q)
            pushp = lower_arm_point(cn, st["lbj"], cn.push_o)
            res[z] = (st["camber"], st["toe_in"], np.linalg.norm(pushp - cn.rocker))
    return {"dz": zs, **{k: np.array([res[z][i] for z in zs]) for i, k in enumerate(("camber", "toe", "push"))}}


def metrics(cn: Corner) -> dict:
    sw = sweep(cn)
    i0 = len(sw["dz"]) // 2
    dg_dz = np.gradient(sw["camber"], sw["dz"])[i0]  # deg/mm, body reference
    roll = 1.0
    comp = -dg_dz * (cn.track / 2) * math.tan(math.radians(roll)) / roll  # share of roll recovered
    rc_y, rc_z = roll_centre(cn)
    rc_y1, rc_z1 = roll_centre(cn, 1.0)
    mr_push = -np.gradient(sw["push"], sw["dz"])[i0]  # pushrod shortening per mm of bump
    kp = cn.ubj - cn.lbj
    kpi = math.degrees(math.atan2(-kp[1], kp[2]))
    caster = math.degrees(math.atan2(kp[0], kp[2]))
    st = wheel_state(cn, solve_corner(cn, 0))
    t = (cn.lbj - cn.lbj[2] / kp[2] * kp)  # kingpin axis at the ground
    scrub = st["cp"][1] - t[1]
    trail = st["cp"][0] - t[0]  # ground point ahead (-x) of the patch = positive trail
    return {"sweep": sw, "dcamber_dz": dg_dz, "roll_comp": comp, "rc_z": rc_z, "rc_z_1deg": rc_z1,
            "rc_y_1deg": rc_y1, "bump_steer": float(np.ptp(sw["toe"])), "toe_slope": np.gradient(sw["toe"], sw["dz"])[i0],
            "mr_push": mr_push, "kpi": kpi, "caster": caster, "scrub": scrub, "trail": trail,
            "camber_range": (float(sw["camber"].min()), float(sw["camber"].max()))}


TARGETS = {"front": {"rc_z": 35.0, "roll_comp": 0.55}, "rear": {"rc_z": 55.0, "roll_comp": 0.5}}


def tune(make, p0, bounds, tag):
    """Two stages: arm pickups (zl, zu, dyu) for roll centre and camber compensation, then the
    tie-rod / toe-link inner point (y, z) for minimum bump steer."""
    from scipy.optimize import least_squares

    tgt = TARGETS[tag]
    lo, hi = np.array(bounds).T
    p = np.array(p0, float)

    def arms(v):
        q = np.r_[v, p[3:]]
        try:
            cn = make(q)
            sw = sweep(cn)
            dg = np.gradient(sw["camber"], sw["dz"])[len(sw["dz"]) // 2]
            comp = -dg * (cn.track / 2) * math.tan(math.radians(1.0))
            _, rcz = roll_centre(cn)
        except Exception:
            return [1e3, 1e3]
        return [(rcz - tgt["rc_z"]) / 10, (comp - tgt["roll_comp"]) / 0.05]

    r1 = least_squares(arms, p[:3], bounds=(lo[:3], hi[:3]), diff_step=0.01)
    p[:3] = r1.x

    def toe(v):
        try:
            sw = sweep(make(np.r_[p[:3], v]))
        except Exception:
            return np.full(13, 1e3)
        return (sw["toe"] - sw["toe"][6]) / 0.01

    r2 = least_squares(toe, p[3:], bounds=(lo[3:], hi[3:]), diff_step=0.01)
    p[3:] = r2.x
    print(f"  tuned {tag}: arms residual {np.round(r1.fun, 2)}, toe residual max {np.abs(r2.fun).max() * 0.01:.3f} deg; "
          f"params {np.round(p, 1)}")
    return make(p), (r1, r2)


# ---------------------------------------------------------------- loads

LOAD_CASES = {  # (long g, lateral g, vertical g); long +ve = braking (force rearward on the car)
    "bump_3g": (0.0, 0.0, 3.0),
    "corner_1.5g": (0.0, 1.5, 1.0),
    "brake_1.5g": (1.5, 0.0, 1.0),
    "brake+corner": (1.2, 1.2, 1.0),
    "accel_0.8g": (-0.8, 0.0, 1.0),
}


def patch_loads(case: str, side: int = 1) -> dict[str, np.ndarray]:
    """Ground force on each tire (N, global axes) for the left (side=+1) or right (-1) corners.
    Lateral g is the car turning right: inertia throws the masses toward +y, so the left side is
    the outside (loaded) wheel and the ground pushes every tire toward -y."""
    ax, ay, az = LOAD_CASES[case]
    W = M_CAR * G
    out = {}
    for tag in ("front", "rear"):
        t = c.TRACK_F if tag == "front" else c.TRACK_R
        fz = W * az / 4  # 50/50 static split (chassis.py)
        fz += (1 if tag == "front" else -1) * W * ax * CG_Z / c.WHEELBASE / 2
        fz += side * W * ay * CG_Z / t * 0.5  # half the lateral transfer on each axle (est.)
        if ax >= 0:
            fx = ax * fz  # braking on all four, in proportion to load
        else:
            fx = ax * W / 2 if tag == "rear" else 0.0  # drive at the rear pair only
        out[tag] = np.array([fx, -ay * fz, fz])
    return out


def link_forces(cn: Corner, F: np.ndarray, drive: bool = False) -> dict[str, np.ndarray]:
    """Axial forces in the six links (tension +) and the force each puts into the frame.
    F acts on the tire at the contact patch (braking, outboard brakes), or at the wheel centre for
    drive torque fed in by the halfshaft. The pushrod is taken to act at the lower ball joint."""
    st = wheel_state(cn, solve_corner(cn, 0))
    at = st["wc"] if drive else st["cp"]
    links = {"lf": (cn.lbj, cn.lf), "lr": (cn.lbj, cn.lr), "push": (cn.lbj, cn.rocker),
             "uf": (cn.ubj, cn.uf), "ur": (cn.ubj, cn.ur), "tie": (cn.tro, cn.tri)}
    A, names = [], []
    for k, (o, i) in links.items():
        u = (i - o) / np.linalg.norm(i - o)  # tension pulls the upright toward the frame
        A.append(np.r_[u, np.cross(o - at, u)])
        names.append(k)
    A = np.array(A).T
    T = np.linalg.solve(A, -np.r_[F, 0, 0, 0])
    out = {}
    for k, tk in zip(names, T):
        o, i = links[k]
        u = (i - o) / np.linalg.norm(i - o)
        out[k] = {"axial": tk, "on_frame": -tk * u, "at": i}
    return out


# Tuned results (build(retune=True) reproduces them): zl, zu, dyu, tie/toe-link inner y, z
TUNED = {"front": [103.4, 319.6, 50.1, 340.0, 166.1], "rear": [135.5, 353.2, 23.6, 385.1, 188.5]}
_CACHE: dict = {}


def corners() -> dict[str, Corner]:
    if not _CACHE:
        _CACHE.update(front=front_corner(TUNED["front"]), rear=rear_corner(TUNED["rear"]))
    return dict(_CACHE)


def build(retune: bool = False) -> dict[str, Corner]:
    if not retune:
        return corners()
    n = c.nodes()
    fy_up = frame_y(0, False)
    front, rf = tune(front_corner, [rail_z(0, True) + 30, rail_z(0, False), 40, 200, 180],
                     [(60, 105), (280, 420), (0, 120), (120, 340), (120, 280)], "front")
    rear, rr = tune(rear_corner, [140, 400, 20, 330, 200],
                    [(100, 200), (330, 470), (0, 60), (200, 450), (120, 280)], "rear")
    del n, fy_up
    return {"front": front, "rear": rear}


def report(corners: dict[str, Corner]) -> dict:
    res = {}
    for tag, cn in corners.items():
        m = metrics(cn)
        res[tag] = m
        print(f"== {tag} ==")
        for k in ("lbj", "ubj", "tro", "lf", "lr", "uf", "ur", "tri", "push_o", "rocker"):
            print(f"  {k:7s} {np.round(getattr(cn, k)).astype(int)}")
        print(f"  static camber {cn.camber0:+.1f} deg, KPI {m['kpi']:.1f} deg, caster {m['caster']:.1f} deg, "
              f"scrub {m['scrub']:.0f} mm, trail {m['trail']:.0f} mm")
        print(f"  roll centre {m['rc_z']:.0f} mm (at 1 deg roll: {m['rc_z_1deg']:.0f} mm high, {m['rc_y_1deg']:.0f} mm off centre)")
        print(f"  camber gain {m['dcamber_dz'] * 25:+.2f} deg per 25 mm bump; recovers {m['roll_comp'] * 100:.0f}% of body roll; "
              f"camber over +-{TRAVEL:.0f} mm: {m['camber_range'][0]:+.2f} to {m['camber_range'][1]:+.2f}")
        print(f"  bump steer {m['bump_steer']:.3f} deg toe over +-{TRAVEL:.0f} mm")
        print(f"  pushrod motion ratio {m['mr_push']:.2f} (pushrod mm per wheel mm)")
    return res


def springs(res: dict) -> dict:
    out = {}
    m_s = (M_CAR - 4 * M_UNSPRUNG) / 4
    k_roll = 0.0
    for tag in ("front", "rear"):
        ride = m_s * (2 * math.pi * RIDE_HZ[tag]) ** 2 / 1000  # N/mm at the tire contact
        wheel = ride * TIRE_RATE / (TIRE_RATE - ride)  # suspension (wheel) rate in series with the tire
        rocker = 1.0 / res[tag]["mr_push"]  # rocker ratio so damper motion = wheel motion
        t = c.TRACK_F if tag == "front" else c.TRACK_R
        k_roll += wheel * t**2 / 2 * math.pi / 180  # N mm per deg
        out[tag] = {"ride": ride, "wheel": wheel, "spring_lbin": wheel / 0.175127, "rocker": rocker}
    arm = CG_Z - (res["front"]["rc_z"] + res["rear"]["rc_z"]) / 2
    out["roll_grad"] = (M_CAR - 4 * M_UNSPRUNG) * G * arm / k_roll
    for tag in ("front", "rear"):
        o = out[tag]
        print(f"  {tag}: ride {RIDE_HZ[tag]} Hz -> wheel rate {o['wheel']:.0f} N/mm (~{o['spring_lbin']:.0f} lb/in spring "
              f"at a 1:1 damper-to-wheel motion); rocker ratio damper/pushrod {o['rocker']:.2f}")
    print(f"  roll gradient on springs alone: {out['roll_grad']:.2f} deg/g")
    return out


def ackermann(cn: Corner) -> dict:
    rows = []
    q = None
    for rack in np.linspace(0, 30, 7):
        ql = solve_corner(cn, 0, rack=rack, guess=q)
        q = ql
        qr = solve_corner(cn, 0, rack=-rack)
        dl = wheel_state(cn, ql)["toe_in"] - wheel_state(cn, solve_corner(cn, 0))["toe_in"]
        dr = wheel_state(cn, qr)["toe_in"] - wheel_state(cn, solve_corner(cn, 0))["toe_in"]
        # rack +y moves the tie rods left: left wheel toes out (turning left), right wheel toes in
        inner, outer = -dl, dr
        if rack == 0:
            rows.append((rack, 0, 0, 0))
            continue
        ideal_outer = math.degrees(math.atan(1 / (1 / math.tan(math.radians(inner)) + cn.track / c.WHEELBASE)))
        pct = (inner - outer) / (inner - ideal_outer) * 100
        rows.append((rack, inner, outer, pct))
    return {"rows": rows}


def loads(corners: dict[str, Corner]) -> dict:
    out = {}
    print("== link loads (N, tension +), left (outside) corner ==")
    print(f"  {'case':13s} {'corner':6s} " + " ".join(f"{k:>7s}" for k in ("lf", "lr", "uf", "ur", "tie", "push")))
    for case in LOAD_CASES:
        pl = patch_loads(case)
        for tag, cn in corners.items():
            drive = case.startswith("accel") and tag == "rear"
            lf = link_forces(cn, pl[tag], drive=drive)
            out[(case, tag)] = lf
            print(f"  {case:13s} {tag:6s} " + " ".join(f"{lf[k]['axial']:7.0f}" for k in ("lf", "lr", "uf", "ur", "tie", "push")))
    return out


MIRROR = np.array([1.0, -1.0, 1.0])


def frame_loads(corners: dict[str, Corner], case: str) -> list[tuple[np.ndarray, np.ndarray, str]]:
    """(point, force on the frame, label) at every inboard pickup of all four corners. Patch loads
    are scaled to the sprung mass (the unsprung parts' own inertia never reaches the frame)."""
    k = (M_CAR - 4 * M_UNSPRUNG) / M_CAR
    out = []
    for side in (1, -1):
        pl = patch_loads(case, side)
        for tag, cn in corners.items():
            F = pl[tag] * k * (MIRROR if side < 0 else 1)  # solve the right side on the mirrored left corner
            lf = link_forces(cn, F, drive=case.startswith("accel") and tag == "rear")
            for name, v in lf.items():
                p, f = v["at"], v["on_frame"]
                if side < 0:
                    p, f = p * MIRROR, f * MIRROR
                out.append((p, f, f"{tag}_{name}_{'L' if side > 0 else 'R'}"))
    return out


def plot(corners, res, ack):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(2, 2, figsize=(13, 9))
    for tag, cn in corners.items():
        sw = res[tag]["sweep"]
        ax[0, 0].plot(sw["camber"], sw["dz"], lw=2, label=tag)
        ax[0, 1].plot(sw["toe"] - sw["toe"][len(sw["toe"]) // 2], sw["dz"], lw=2, label=tag)
    ax[0, 0].set(xlabel="camber, deg (body reference)", ylabel="wheel travel, mm (bump +)", title="Camber vs travel")
    ax[0, 1].set(xlabel="toe change, deg (toe-in +)", ylabel="wheel travel, mm", title="Bump steer")
    ax[0, 1].set_xlim(-0.3, 0.3)
    rows = ack["rows"][1:]
    ax[1, 0].plot([r[1] for r in rows], [r[2] for r in rows], "o-", lw=2, label="outer wheel")
    inn = np.array([r[1] for r in rows])
    ideal = np.degrees(np.arctan(1 / (1 / np.tan(np.radians(inn)) + c.TRACK_F / c.WHEELBASE)))
    ax[1, 0].plot(inn, inn, "--", color="gray", lw=1, label="parallel")
    ax[1, 0].plot(inn, ideal, ":", color="black", lw=1.5, label="100% Ackermann")
    ax[1, 0].set(xlabel="inner wheel steer, deg", ylabel="outer wheel steer, deg", title="Steering")
    # front view, front corner
    cn = corners["front"]
    st = wheel_state(cn, solve_corner(cn, 0))
    a = ax[1, 1]
    for p, q, col in ((cn.lf, st["lbj"], "#2c3e50"), (cn.uf, st["ubj"], "#2c3e50"), (cn.tri, cn.tro, "#16a085"),
                      (cn.push_o, cn.rocker, "#c0392b")):
        a.plot([p[1], q[1]], [p[2], q[2]], "-o", color=col, lw=2, ms=4)
    a.plot([st["lbj"][1], st["ubj"][1]], [st["lbj"][2], st["ubj"][2]], "-", color="#7f8c8d", lw=4)
    w = st["wc"]
    a.add_patch(plt.Rectangle((w[1] - c.TIRE_W / 2, w[2] - c.WHEEL_R), c.TIRE_W, 2 * c.WHEEL_R, fill=False, lw=1))
    a.axhline(0, color="black", lw=0.8)
    ic = front_view_ic(cn, st)
    a.plot([st["cp"][1], 0], [st["cp"][2], res["front"]["rc_z"]], ":", color="gray")
    a.plot(0, res["front"]["rc_z"], "kx", ms=10)
    a.text(10, res["front"]["rc_z"] + 15, f"roll centre {res['front']['rc_z']:.0f} mm", fontsize=9)
    del ic
    a.set(xlim=(-50, 760), ylim=(-30, 560), aspect="equal", title="Front corner, front view (left)", xlabel="y, mm",
          ylabel="z, mm")
    for axx in ax.flat[:3]:
        axx.grid(alpha=0.3)
        axx.legend(fontsize=9)
    fig.suptitle("07-011 suspension kinematics (suspension.py)")
    fig.tight_layout()
    c.OUT.mkdir(exist_ok=True)
    fig.savefig(c.OUT / "suspension.png", dpi=110)


def clearances(corners) -> None:
    """Rear pushrod and arms vs the halfshaft (segment-to-segment distance)."""
    def seg(p, q, r, s):
        best = 1e9
        for a in np.linspace(0, 1, 60):
            x = p + (q - p) * a
            v = s - r
            b = np.clip((x - r) @ v / (v @ v), 0, 1)
            best = min(best, np.linalg.norm(x - (r + v * b)))
        return best

    cn = corners["rear"]
    shaft = (P(c.WHEELBASE, 75, c.DIFF_Z), P(c.WHEELBASE, c.TRACK_R / 2 - 110, c.WHEEL_R))
    for name, (p, q) in {"pushrod": (cn.push_o, cn.rocker), "lower arm front leg": (cn.lf, cn.lbj),
                         "lower arm rear leg": (cn.lr, cn.lbj), "upper arm front leg": (cn.uf, cn.ubj),
                         "upper arm rear leg": (cn.ur, cn.ubj), "toe link": (cn.tri, cn.tro)}.items():
        d = seg(p, q, *shaft)
        print(f"  rear {name:20s} to halfshaft axis: {d:5.0f} mm")


def main():
    corners = build(retune="--tune" in sys.argv)
    res = report(corners)
    print("== springs ==")
    sp = springs(res)
    ack = ackermann(corners["front"])
    print("== steering ==")
    for rack, i, o, pct in ack["rows"][1:]:
        print(f"  rack {rack:4.0f} mm: inner {i:5.1f} deg, outer {o:5.1f} deg, Ackermann {pct:4.0f}%")
    print("== clearances ==")
    clearances(corners)
    lds = loads(corners)
    plot(corners, res, ack)
    return corners, res, sp, lds


if __name__ == "__main__":
    main()
