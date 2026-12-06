# Rolling-chassis packaging prototype (draft 0)

A **layout model**, not an engineered frame. It checks that the driver, four Tesla Model S modules
([battery-options.md](../battery-options.md)), a motor, a controller and 13" wheels fit inside the
spec's wheelbase and track, and estimates mass, weight distribution and CG height. Tube sizes, frame
nodes and suspension points are placeholders for spec Phase 2 (frame FEA, kinematics).

```bash
~/.venvs/cadquery/bin/python chassis.py   # writes out/*.step, *.png (and *.stl, not committed)
```

## Inputs

| Item             | Value                                                                                  | Source                   |
| ---------------- | -------------------------------------------------------------------------------------- | ------------------------ |
| Wheelbase, track | 1700 mm; 1250 front / 1200 rear                                                        | Spec R3                  |
| Wheels           | 13" with 20.5 × 7 tire (521 mm OD)                                                     | Assumed for D3           |
| Battery          | 4 × Tesla Model S module, 665 × 302 × 79 mm, 25 kg                                     | EV West listing          |
| Motor            | Motenergy ME1616: 280 mm × 178 mm, 24 kg                                               | Electric MotorSport page |
| Controller       | Sevcon Gen4 Size 6 on 330 × 280 mm heatsink, ~6.6 kg                                   | Sevcon manual + estimate |
| Driver           | Range 5'7"–6'2" (1702–1880 mm), up to 100 kg; body dimensions **derived from stature** | George, 2026-12-05       |
| Frame            | 1.0" tube, ~36 kg incl. 25% for nodes and brackets                                     | Estimate                 |
| Misc             | BMS, wiring, seat, brakes: 20 kg                                                       | Estimate                 |

## Two battery layouts

With-driver figures use the largest driver (6'2", 100 kg).

| Layout                                                       | Car mass | With driver | Front/rear (with driver) | CG height |
| ------------------------------------------------------------ | -------- | ----------- | ------------------------ | --------- |
| **rear_stack**: 4 modules flat, stacked behind the main hoop | ~267 kg  | ~367 kg     | **39/61**                | ~334 mm   |
| **side_pods**: 2 modules on edge each side of the driver     | ~268 kg  | ~368 kg     | **49/51**                | ~326 mm   |

![side_pods](out/proto-chassis-side_pods.png)

![rear_stack](out/proto-chassis-rear_stack.png)

## What it shows

- **Side pods win on balance.** 49/51 is in the usual range for a rear-drive racer; 38/62 is very
  tail-heavy (oversteer-prone, light steering). It also lowers the CG slightly.
- **Car mass lands at ~267 kg** with the ME1616, under the R4 target (≤ 300 kg).
- **Side pods cost cockpit width** (frame half-width ~416 mm at the hoops) and put HV beside the
  driver: they need their own fire-retardant containers, a firewall to the driver, and the side
  impact structure designed around them.
- **The rear frame is mostly empty** in the side-pod layout: room for the charger, cooling and LV
  battery, or a shorter wheelbase (the 1650 mm end of R3).

## Driver fit (derived from stature, not measured)

The car must fit drivers from 5'7" to 6'2", up to 220 lb (George, 2026-12-05). The frame is sized
for the largest; the model checks both ends.

| Driver                 | Helmet to hoop line (FSAE ≥ 50 mm) | Helmet below main hoop top | Feet short of bulkhead |
| ---------------------- | ---------------------------------- | -------------------------- | ---------------------- |
| 5'7" (1702 mm), 91 kg  | ~181 mm                            | ~204 mm                    | ~272 mm                |
| 6'2" (1880 mm), 100 kg | ~109 mm                            | ~114 mm                    | ~169 mm                |

- **Hoops stay at their current height.** The 6'2" driver still clears the FSAE line by ~60 mm more
  than required, so there is only modest room to lower them (~50 mm) without losing margin.
- **Pedal box or seat must adjust ~100 mm** to cover the leg-length range. An adjustable pedal box
  (sliding on the floor rails) is the usual answer; a fixed seat with swappable foam inserts covers
  torso height and width.
- **Cockpit width:** sized for a ~450 mm hip space (the 220 lb driver); side pods need a ~830 mm
  wide frame at the hoops.
- These are stature-based estimates. Shoulder width at the main hoop and knee clearance under the
  steering wheel for the 6'2" driver are the next things to check with real measurements.

## Not modelled yet

Real hoop bracing and FSAE tube sizes, suspension geometry (wishbones are illustrative), steering,
pedal box, seat, firewall, accumulator containers, chain line, and cooling.
