"""Aero trade-off for 07-011: downforce (grip) vs drag (energy, run time, top speed).

Simple steady-state estimates, not a lap simulation. Each package is a CL*A and
CD*A pair (m^2) from aero-options.md. Speed distributions are uniform between a
low and high speed, a crude stand-in for a lap.

Run: python3 aero_tradeoff.py
"""

RHO = 1.2  # kg/m^3
G = 9.81
MASS = 404.0  # kg with the 6'2" driver (proto-chassis draft 1)
MU = 1.5  # tire friction coefficient, slick on a warm surface (est.)
P_MAX = 55_000.0  # W, ME1616 peak
DRIVE_EFF = 0.88  # motor + controller (est.)
USABLE_KWH = 21.0 * 0.8
P_AVG_BASE = 15_000.0  # W at pace, no aero (spec §7.1)
CDA_BASE = 0.8  # m^2, open-wheel car + driver, no aero (est.; see aero-options.md)
CRR = 0.015

PACKAGES = {  # name: (CL*A, CD*A, mass kg)
    "bodywork only": (0.3, 0.8, 7.0),
    "bodywork + undertray": (1.3, 0.9, 14.0),
    "full (wings + undertray)": (3.5, 1.5, 24.0),
}
PROFILES = {"autocross": (40.0, 80.0), "track day": (60.0, 130.0)}


def mean_v3(lo: float, hi: float) -> float:
    a, b = lo / 3.6, hi / 3.6
    return (b**4 - a**4) / (4 * (b - a))


def top_speed(cda: float, mass: float) -> float:
    v = 10.0
    for _ in range(200):  # P_MAX * eff = drag + rolling
        f = (P_MAX * DRIVE_EFF) / v
        v = ((f - CRR * mass * G) / (0.5 * RHO * cda)) ** 0.5
    return v * 3.6


def main() -> None:
    print(f"{'package':26s} {'profile':10s} {'+drag kW':>8s} {'run min':>8s} {'grip +% @60':>11s} {'@100':>6s} {'top km/h':>8s}")
    for name, (cla, cda, m_aero) in PACKAGES.items():
        m = MASS + m_aero
        for prof, (lo, hi) in PROFILES.items():
            dp = 0.5 * RHO * (cda - CDA_BASE) * mean_v3(lo, hi) / DRIVE_EFF
            run = USABLE_KWH * 1000 / (P_AVG_BASE + dp) * 60
            grip = []
            for kmh in (60, 100):
                v = kmh / 3.6
                down = 0.5 * RHO * cla * v * v
                grip.append(100 * ((m * G + down) / m / G - 1))  # lateral capacity vs 1 g * MU baseline
            print(f"{name:26s} {prof:10s} {dp / 1000:8.1f} {run:8.0f} {grip[0]:11.0f} {grip[1]:6.0f} {top_speed(cda, m):8.0f}")


if __name__ == "__main__":
    main()
