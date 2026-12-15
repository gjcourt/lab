"""Road roadster: energy, range and performance budget (07-011, design-spec R2, D2, D14).

Masses and CG come from road_layout.py (estimates). Everything here is a first-order estimate:
road load = aero + rolling + accessories, divided by a drivetrain efficiency. Inputs marked (est.)
are assumptions to replace with measured or sourced values.

Run: ~/.venvs/cadquery/bin/python road_budget.py
"""

from __future__ import annotations

import math

import road_layout as r

G, RHO = 9.81, 1.2
CDA = 0.65  # m^2, open roadster (est.): Cd ~0.40 x ~1.6 m^2 frontal area
CRR = 0.011  # road tires (est.)
ETA = 0.85  # battery to wheel at cruise (est.): inverter, motor, reduction, wiring
AUX_W = 300.0  # lights, pumps, fans, 12 V loads (est.)
USABLE = 0.90  # usable fraction of nominal pack energy (est.)
PACK_KWH = len([p for p in r.battery() if p.name.startswith("module")]) * 5.3
PACK_V = 22.8 * len([p for p in r.battery() if p.name.startswith("module")])  # modules in series (D14)
PEAK_KW_AT_400V = 180.0  # Tesla Model S small drive unit (openinverter wiki)
PEAK_KW = PEAK_KW_AT_400V * PACK_V / 400  # "proportionally less power" at lower voltage (est.)
PEAK_A = 500 * 1.5  # Tesla module ~500 A continuous, ~750 A for 10 s (battery-options.md)
MU = 1.0  # road tire grip on dry asphalt (est.)


def car_mass(occupants: int) -> float:
    parts = r.build()
    keep = [p for p in parts if "6'2" not in p.name]
    return sum(p.mass for p in keep) + 100.0 * occupants


def wh_per_mile(m: float, mph: float, eta: float = ETA) -> float:
    v = mph * 0.44704
    p = (0.5 * RHO * CDA * v**3 + CRR * m * G * v) / eta + AUX_W
    return p / mph


def city_wh_per_mile(m: float) -> float:
    """Stop-and-go: ~25 mph average, plus a stop every ~0.25 mi from 30 mph, 60% recovered by regen
    (est.)."""
    base = wh_per_mile(m, 25)
    v = 30 * 0.44704
    stop_wh = 0.5 * m * v**2 / 3600 * (1 / ETA - 0.6 * ETA)
    return base + stop_wh * 4  # 4 stops per mile


def main() -> None:
    usable_kwh = PACK_KWH * USABLE
    m1, m2 = car_mass(1), car_mass(2)
    print(f"pack {PACK_KWH:.0f} kWh nominal, {usable_kwh:.0f} kWh usable (est.); car + driver {m1:.0f} kg, + passenger {m2:.0f} kg")
    print(f"{'driving':28s} {'Wh/mi':>6s} {'range mi':>9s}  (driver only / two adults)")
    cases = [("city, stop-and-go", lambda m: city_wh_per_mile(m))]
    cases += [(f"steady {mph} mph", (lambda mph: lambda m: wh_per_mile(m, mph))(mph)) for mph in (45, 55, 65, 70, 75)]
    mixed = lambda m: 0.7 * city_wh_per_mile(m) + 0.3 * wh_per_mile(m, 65)  # noqa: E731
    cases.append(("mixed: 70% city / 30% at 65", mixed))
    for label, f in cases:
        a, b = f(m1), f(m2)
        print(f"{label:28s} {a:6.0f} {usable_kwh * 1000 / a:9.0f}  / {usable_kwh * 1000 / b:.0f}")
    trip = 2 * 70 * wh_per_mile(m2, 68) / 1000
    print(f"SF-Healdsburg round trip (~140 mi at 68 mph, two adults): {trip:.0f} kWh, {100 * (1 - trip / usable_kwh):.0f}% left")
    # performance
    p_batt = PACK_V * PEAK_A / 1000
    p = min(PEAK_KW, p_batt) * 1000 * 0.9
    m = m1
    front = r.WHEELBASE  # rear-drive traction limit: rear axle load + weight transfer
    parts = [x for x in r.build() if "passenger" not in x.name]
    cx = sum(x.mass * x.solid.Center().x for x in parts) / sum(x.mass for x in parts)
    cz = sum(x.mass * x.solid.Center().z for x in parts) / sum(x.mass for x in parts)
    a_trac = MU * G * (cx / front) / (1 - MU * cz / front)
    t, v = 0.0, 0.0
    while v < 26.82:
        a = min(a_trac, p / max(m * v, 1e-6)) - (0.5 * RHO * CDA * v**2 + CRR * m * G) / m
        v += a * 0.01
        t += 0.01
    print(f"peak power: drive unit ~{PEAK_KW:.0f} kW at {PACK_V:.0f} V (est.), pack ~{p_batt:.0f} kW at 750 A -> {min(PEAK_KW, p_batt):.0f} kW")
    print(f"0-60 mph with driver: ~{t:.1f} s (traction-limited launch at {a_trac / G:.2f} g, est.)")
    print(f"AC charge 10-100% at 6.6 kW: ~{0.9 * PACK_KWH / 6.6 / 0.9:.1f} h")


if __name__ == "__main__":
    main()
