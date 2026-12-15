"""Lap energy check for the 30-minute session (07-011, D22: George, 2026-12-11).

Does the Volt gen 2 pack last one 30-minute track session at full pace, and how much heat do the
pack and the drive unit make doing it?

Method: a point-mass lap simulation (forward pass limited by power and traction, backward pass
limited by braking, corners at the grip limit) on a REPRESENTATIVE road course with Thunderhill
East's length (~4.8 km, ~3 mi). The corner list below is made up to look like a club circuit; it is
not Thunderhill's real geometry. Every input marked (est.) is an assumption.

Run: ~/.venvs/cadquery/bin/python lap_energy.py
"""

from __future__ import annotations

import numpy as np

G, RHO = 9.81, 1.2
M = 717.0  # kg, car ~617 + driver ~100 (single_layouts / crash_box, est.)
CDA = 0.60  # m^2, open-wheel car with body, no wings (est.)
CRR = 0.012  # (est.)
MU = 1.10  # 200-treadwear track tyre, lateral and braking (est.)
REAR = 0.60  # static rear weight fraction (40/60, single_layouts.py)
P_BATT = 120e3  # W, pack power the controller is capped to (GM's ~120 kW, D22)
ETA_DRIVE = 0.88  # battery to wheel, motor + inverter + gearbox (est.)
REGEN_KW = 40e3  # W at the wheel, regen cap (est.: pack charge acceptance, brake balance)
ETA_REGEN = 0.80  # wheel to battery (est.)
E_PACK = 18.4  # kWh nominal (GM)
E_USABLE = (14.0, 16.0)  # kWh: GM's window, and a wider one the BECM may allow (est.)
V_NOM = 355.0  # V
R_PACK = 0.09  # ohm, 96s2p of ~1.8 mOhm cells (est., no datasheet read)
SESSION_MIN = 30.0
DS = 1.0  # m

# (straight before the corner [m], corner radius [m], corner angle [deg]); representative only
TRACK = [
    (800, 25, 170), (160, 60, 90), (200, 120, 60), (130, 40, 100), (260, 250, 45),
    (120, 30, 120), (400, 80, 75), (160, 35, 90), (240, 150, 50), (100, 20, 160),
    (260, 60, 80), (180, 45, 95), (140, 200, 40), (200, 30, 110), (180, 70, 85),
]


def course():
    """Return per-metre arrays: max corner speed (inf on straights)."""
    vmax = []
    for straight, r, ang in TRACK:
        vmax += [np.inf] * int(straight / DS)
        n = int(r * np.radians(ang) / DS)
        vmax += [np.sqrt(MU * G * r)] * n
    return np.array(vmax)


def lap():
    vlim = course()
    n = len(vlim)
    v = np.minimum(vlim, 80.0)
    fwd = np.empty(n)
    fwd[0] = v[-1] if np.isfinite(v[-1]) else 20.0
    for i in range(1, n):  # accelerate
        u = max(fwd[i - 1], 1.0)
        drag = 0.5 * RHO * CDA * u**2 + CRR * M * G
        f_trac = MU * M * G * REAR
        f_pow = P_BATT * ETA_DRIVE / u
        a = (min(f_trac, f_pow) - drag) / M
        fwd[i] = min(vlim[i], np.sqrt(max(u**2 + 2 * a * DS, 0.0)))
    bwd = fwd.copy()
    for _ in range(2):  # brake (wrap once so the end of the lap brakes for turn 1)
        for i in range(n - 2, -1, -1):
            u = bwd[i + 1]
            drag = 0.5 * RHO * CDA * u**2 + CRR * M * G
            a = (MU * M * G + drag) / M
            bwd[i] = min(bwd[i], np.sqrt(u**2 + 2 * a * DS))
        bwd[-1] = min(bwd[-1], bwd[0])
    v = np.maximum(bwd, 1.0)
    dt = DS / v
    t = dt.sum()
    # wheel power along the lap
    dv = np.diff(np.append(v, v[0]))
    a = (v + dv) ** 2 / 2 - v**2 / 2  # specific KE change per metre
    f = M * a / DS + 0.5 * RHO * CDA * v**2 + CRR * M * G
    p_wheel = f * v
    p_batt = np.where(p_wheel > 0, p_wheel / ETA_DRIVE, -np.minimum(-p_wheel, REGEN_KW) * ETA_REGEN)
    p_batt = np.clip(p_batt, -REGEN_KW * ETA_REGEN, P_BATT)
    e_batt = (p_batt * dt).sum() / 3.6e6  # kWh
    e_drive_loss = (np.where(p_wheel > 0, p_wheel / ETA_DRIVE - p_wheel, 0) * dt).sum() / 3.6e6
    i = p_batt / V_NOM
    i_rms = np.sqrt((i**2 * dt).sum() / t)
    return dict(len_km=n * DS / 1000, t=t, vavg=n * DS / t, vmax=v.max(), e=e_batt, drive_loss=e_drive_loss,
                p_avg=e_batt * 3.6e6 / t, i_rms=i_rms, i_peak=i.max())


def main():
    global P_BATT
    r = lap()
    laps = SESSION_MIN * 60 / r["t"]
    need = laps * r["e"]
    print(f"representative course {r['len_km']:.2f} km: lap {r['t'] // 60:.0f}:{r['t'] % 60:04.1f}, "
          f"avg {r['vavg'] * 3.6:.0f} km/h, top {r['vmax'] * 3.6:.0f} km/h")
    print(f"battery energy per lap {r['e']:.2f} kWh (net of regen); average pack power {r['p_avg'] / 1e3:.0f} kW")
    print(f"30 min = {laps:.1f} laps -> {need:.1f} kWh; usable {E_USABLE[0]:.0f}-{E_USABLE[1]:.0f} kWh "
          f"-> lasts {E_USABLE[0] / r['e'] * r['t'] / 60:.0f}-{E_USABLE[1] / r['e'] * r['t'] / 60:.0f} min at full pace")
    for cap in (100e3, 80e3, 60e3, 50e3, 40e3):
        keep, P_BATT = P_BATT, cap
        c = lap()
        P_BATT = keep
        print(f"  power cap {cap / 1e3:.0f} kW: lap +{c['t'] - r['t']:.1f} s, {c['e']:.2f} kWh/lap, "
              f"lasts {E_USABLE[0] / c['e'] * c['t'] / 60:.0f}-{E_USABLE[1] / c['e'] * c['t'] / 60:.0f} min")
    keep, P_BATT = P_BATT, 80e3  # George 2026-12-11: ~80 kW track map
    t80 = lap()
    P_BATT = keep
    print(f"track map 80 kW heat: pack ~{t80['i_rms'] ** 2 * R_PACK / 1e3:.1f} kW, drive unit + inverter "
          f"~{t80['drive_loss'] * 3.6e6 / t80['t'] / 1e3:.1f} kW")
    q_pack = r["i_rms"] ** 2 * R_PACK
    q_drive = r["drive_loss"] * 3.6e6 / r["t"]
    print(f"heat at full pace: pack ~{q_pack / 1e3:.1f} kW (I_rms {r['i_rms']:.0f} A, peak {r['i_peak']:.0f} A, "
          f"R {R_PACK * 1e3:.0f} mOhm est.), drive unit + inverter ~{q_drive / 1e3:.1f} kW")


if __name__ == "__main__":
    main()
