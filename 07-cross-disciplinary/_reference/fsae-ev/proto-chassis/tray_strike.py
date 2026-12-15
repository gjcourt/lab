"""Ground strike on the battery bay tray (07-011): hand check, 2026-12-11.

The tray is 2 mm 5052-H32 bonded and riveted under the bay floor tubes (25.4 mm deep), so between
tubes it has ~25 mm before it touches the pack's base. With the mid-bay crossmember, no point under
the pack is more than ~160 mm from a tube (single_frame.py study). Model a point strike there as a
circular plate of radius a = 160 mm under a central point load:

- plastic collapse (yield-line): P = 2*pi*Mp simply supported, 4*pi*Mp clamped, Mp = sy*t^2/4. It is
  independent of the radius: a point load punches a dent whatever the span.
- elastic deflection: w = P a^2 / (16 pi D) clamped, x (3+nu)/(1+nu) simply supported.

Membrane action carries more load after large deflection, but the dent is permanent. All inputs
are estimates; a real strike is a dynamic, distributed load.

Run: python3 tray_strike.py
"""

import math

E, NU, SY = 70e3, 0.33, 193.0  # MPa, 5052-H32 (typical)
A = 160.0  # mm, farthest point under the pack from a tube
GAP = 25.4  # mm, tray to pack base (tube depth)
CAR_N = 717 * 9.81  # car + driver weight


def check(t: float) -> None:
    mp = SY * t**2 / 4
    d = E * t**3 / (12 * (1 - NU**2))
    p_ss, p_cl = 2 * math.pi * mp, 4 * math.pi * mp
    w_cl = p_cl * A**2 / (16 * math.pi * d)
    w_ss = p_ss * A**2 / (16 * math.pi * d) * (3 + NU) / (1 + NU)
    print(f"t = {t:.1f} mm ({2.68e-6 * t * 1080 * 606 * 1.0:.1f} kg): dents at {p_ss / 1e3:.1f}-{p_cl / 1e3:.1f} kN "
          f"({p_ss / CAR_N:.0%}-{p_cl / CAR_N:.0%} of car weight); elastic deflection at that load "
          f"~{w_cl:.0f}-{w_ss:.0f} mm against a {GAP:.0f} mm gap")


if __name__ == "__main__":
    for t in (2.0, 3.0, 4.0, 5.0):
        check(t)
