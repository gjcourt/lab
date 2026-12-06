# Rolling-chassis packaging prototype (draft 0)

A **layout model**, not an engineered frame. It checks that the driver, four Tesla Model S modules
([battery-options.md](../battery-options.md)), a motor, a controller and 13" wheels fit inside the
spec's wheelbase and track, and estimates mass, weight distribution and CG height. Tube sizes, frame
nodes and suspension points are placeholders for spec Phase 2 (frame FEA, kinematics).

```bash
~/.venvs/cadquery/bin/python chassis.py   # writes out/*.step, *.png (and *.stl, not committed)
```

## Inputs

| Item             | Value                                                                                         | Source                   |
| ---------------- | --------------------------------------------------------------------------------------------- | ------------------------ |
| Wheelbase, track | 1700 mm; 1250 front / 1200 rear                                                               | Spec R3                  |
| Wheels           | 13" with 20.5 × 7 tire (521 mm OD)                                                            | Assumed for D3           |
| Battery          | 4 × Tesla Model S module, 665 × 302 × 79 mm, 25 kg                                            | EV West listing          |
| Motor            | Motenergy ME1616: 280 mm × 178 mm, 24 kg                                                      | Electric MotorSport page |
| Controller       | Sevcon Gen4 Size 6 on 330 × 280 mm heatsink, ~6.6 kg                                          | Sevcon manual + estimate |
| Driver           | George: 5'7" (1702 mm), ~91 kg; seated height, leg length, hip width **derived from stature** | George, 2026-12-05       |
| Frame            | 1.0" tube, ~36 kg incl. 25% for nodes and brackets                                            | Estimate                 |
| Misc             | BMS, wiring, seat, brakes: 20 kg                                                              | Estimate                 |

## Two battery layouts

| Layout                                                       | Car mass | With driver | Front/rear (with driver) | CG height |
| ------------------------------------------------------------ | -------- | ----------- | ------------------------ | --------- |
| **rear_stack**: 4 modules flat, stacked behind the main hoop | ~267 kg  | ~358 kg     | **38/62**                | ~320 mm   |
| **side_pods**: 2 modules on edge each side of the driver     | ~268 kg  | ~359 kg     | **49/51**                | ~313 mm   |

![side_pods](out/proto-chassis-side_pods.png)

![rear_stack](out/proto-chassis-rear_stack.png)

## What it shows

- **Side pods win on balance.** 49/51 is in the usual range for a rear-drive racer; 38/62 is very
  tail-heavy (oversteer-prone, light steering). It also lowers the CG slightly.
- **Car mass lands at ~267 kg** with the ME1616, under the R4 target (≤ 300 kg).
- **Side pods cost cockpit width** (frame half-width ~390 mm at the hoops) and put HV beside the
  driver: they need their own fire-retardant containers, a firewall to the driver, and the side
  impact structure designed around them.
- **The rear frame is mostly empty** in the side-pod layout: room for the charger, cooling and LV
  battery, or a shorter wheelbase (the 1650 mm end of R3).

## Driver fit (derived from stature, not measured)

- **Helmet clearance:** ~180 mm below the line joining the hoop tops (FSAE asks ≥ 50 mm) and ~200 mm
  below the main hoop top. The hoops could come down ~130 mm if the car is sized only for George,
  which lowers the CG and saves tube; taller drivers would then not fit.
- **Legs:** feet reach ~270 mm short of the front bulkhead, enough for a pedal box.
- **Cockpit width:** side pods need a ~810 mm wide frame at the hoops with a ~430 mm hip space.

## Not modelled yet

Real hoop bracing and FSAE tube sizes, suspension geometry (wishbones are illustrative), steering,
pedal box, seat, firewall, accumulator containers, chain line, and cooling.
