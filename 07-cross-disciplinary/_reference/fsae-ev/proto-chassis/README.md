# Rolling-chassis packaging prototype (draft 0)

A **layout model**, not an engineered frame. It checks that the driver, four Tesla Model S modules
([battery-options.md](../battery-options.md)), a motor, a controller and 13" wheels fit inside the
spec's wheelbase and track, and estimates mass, weight distribution and CG height. Tube sizes, frame
nodes and suspension points are placeholders for spec Phase 2 (frame FEA, kinematics).

```bash
~/.venvs/cadquery/bin/python chassis.py   # writes out/*.step, *.png (and *.stl, not committed)
```

## Inputs

| Item             | Value                                                | Source                    |
| ---------------- | ---------------------------------------------------- | ------------------------- |
| Wheelbase, track | 1700 mm; 1250 front / 1200 rear                      | Spec R3                   |
| Wheels           | 13" with 20.5 × 7 tire (521 mm OD)                   | Assumed for D3            |
| Battery          | 4 × Tesla Model S module, 665 × 302 × 79 mm, 25 kg   | EV West listing           |
| Motor            | Motenergy ME1616: 280 mm × 178 mm, 24 kg             | Electric MotorSport page  |
| Controller       | Sevcon Gen4 Size 6 on 330 × 280 mm heatsink, ~6.6 kg | Sevcon manual + estimate  |
| Driver           | 80 kg seated envelope                                | **Placeholder** (D6 open) |
| Frame            | 1.0" tube, ~36 kg incl. 25% for nodes and brackets   | Estimate                  |
| Misc             | BMS, wiring, seat, brakes: 20 kg                     | Estimate                  |

## Two battery layouts

| Layout                                                       | Car mass | With driver | Front/rear (with driver) | CG height |
| ------------------------------------------------------------ | -------- | ----------- | ------------------------ | --------- |
| **rear_stack**: 4 modules flat, stacked behind the main hoop | ~267 kg  | ~347 kg     | **39/61**                | ~313 mm   |
| **side_pods**: 2 modules on edge each side of the driver     | ~267 kg  | ~347 kg     | **50/50**                | ~305 mm   |

![side_pods](out/proto-chassis-side_pods.png)

![rear_stack](out/proto-chassis-rear_stack.png)

## What it shows

- **Side pods win on balance.** 50/50 is in the usual range for a rear-drive racer; 39/61 is very
  tail-heavy (oversteer-prone, light steering). It also lowers the CG slightly.
- **Car mass lands at ~267 kg** with the ME1616, under the R4 target (≤ 300 kg).
- **Side pods cost cockpit width** (frame half-width ~390 mm at the hoops) and put HV beside the
  driver: they need their own fire-retardant containers, a firewall to the driver, and the side
  impact structure designed around them.
- **The rear frame is mostly empty** in the side-pod layout: room for the charger, cooling and LV
  battery, or a shorter wheelbase (the 1650 mm end of R3).

## Not modelled yet

Real hoop bracing and FSAE tube sizes, suspension geometry (wishbones are illustrative), steering,
pedal box, seat, firewall, accumulator containers, chain line, and cooling.
