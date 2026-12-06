# Rolling-chassis packaging prototype (draft 1)

A **layout model**, not an engineered frame. Draft 1 (2026-12-06) places the chosen parts from the
component write-ups and checks that they fit together, then estimates mass, weight distribution and
CG height. Tube sizes, frame nodes and suspension points are still placeholders for spec Phase 2
(frame FEA, kinematics).

```bash
~/.venvs/cadquery/bin/python chassis.py   # writes out/*.step, *.png (and *.stl, not committed)
```

![side_pods](out/proto-chassis-side_pods.png)

## Inputs

| Item             | Value                                                                                  | Source                   |
| ---------------- | -------------------------------------------------------------------------------------- | ------------------------ |
| Wheelbase, track | 1700 mm; 1250 front / 1200 rear                                                        | Spec R3                  |
| Wheels           | 13" with 20.5 × 7 tire (521 mm OD)                                                     | D3 (decided)             |
| Battery          | 4 × Tesla Model S module, 665 × 302 × 79 mm, 25 kg                                     | EV West listing          |
| Motor            | Motenergy ME1616: 280 mm × 178 mm, 24 kg                                               | Electric MotorSport page |
| Controller       | Sevcon Gen4 Size 6 on 330 × 280 mm heatsink, ~6.6 kg                                   | Sevcon manual + estimate |
| Driver           | Range 5'7"–6'2" (1702–1880 mm), up to 100 kg; body dimensions **derived from stature** | George, 2026-12-05       |
| Frame            | 1.0" tube, ~36 kg incl. 25% for nodes and brackets                                     | Estimate                 |
| Misc             | BMS, wiring, seat, brakes: 20 kg                                                       | Estimate                 |

## What draft 1 adds

| Group          | Modelled as                                                                                                 | Write-up                                                |
| -------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| Final drive    | ME1616 360 mm ahead of the axle; #520 chain 12T:72T; Taylor MK4 diff 40 mm above the hub line; tripod axles | [drivetrain-options.md](../drivetrain-options.md)       |
| Corners        | 13" rim and 20.5×7 tire, upright and hub, ~230 mm rotor and GP200 caliper, A-arms, pushrod, rocker, Öhlins  | [uprights-options.md](../uprights-options.md)           |
| Steering       | Kaz rack ahead of the front axle under the legs; column between the legs; quick-release wheel               | [chassis-parts-options.md](../chassis-parts-options.md) |
| Driver cell    | Pedal box on a sliding floor plate; seat base and reclined back; firewalls behind and beside the driver     | [chassis-parts-options.md](../chassis-parts-options.md) |
| HV and support | HV box (EV200s, fuse, IMD, Orion); radiator, fan and pump; DC-DC and 12 V battery                           | [hv-systems-options.md](../hv-systems-options.md)       |

A clash check (pairwise solid intersection) found the driver's back through the main hoop and the
controller in the driver's space. Draft 1 fixes both: the main hoop moves back 100 mm (x = 1160) and
up to 1210 mm, the motor moves closer to the diff, the front bulkhead moves forward 70 mm for pedal
room, and the torso envelope is a 260 mm-deep box rather than a 420 mm cylinder. **There is no tube
over the driver's head:** the hoops are braced fore and aft, and the FSAE helmet line between their
tops is a rule, not a member.

## Two battery layouts

With-driver figures use the largest driver (6'2", 100 kg).

| Layout                                                       | Car mass | With driver | Front/rear (with driver) | CG height |
| ------------------------------------------------------------ | -------- | ----------- | ------------------------ | --------- |
| **rear_stack**: 4 modules flat, stacked behind the main hoop | ~306 kg  | ~406 kg     | **40/60**                | ~330 mm   |
| **side_pods**: 2 modules on edge each side of the driver     | ~304 kg  | ~404 kg     | **48/52**                | ~321 mm   |

![rear_stack](out/proto-chassis-rear_stack.png)

## What it shows

- **Side pods still win on balance:** 48/52 with the driver, against 40/60 for the rear stack.
- **Car mass is ~304 kg, just over the R4 target (≤ 300 kg).** Draft 0's ~268 kg left out brakes,
  dampers, steering, pedals, seat, firewalls and the HV and cooling parts. The frame (~36 kg) and
  the wheel and tire masses (~9 kg per corner) are estimates; FEA-sized tubes are the place to win
  the last few kilograms.
- **The #520 72T sprocket clears the ground by ~118 mm** with the diff raised 40 mm.
- **Side pods cost cockpit width** (frame half-width ~416 mm at the hoops) and put HV beside the
  driver: they need fire-retardant containers, firewalls and side-impact structure designed around
  them.
- **The rear frame has room** for the HV box, radiator, DC-DC and 12 V battery behind the main hoop.

## Driver fit (derived from stature, not measured)

The car must fit drivers from 5'7" to 6'2", up to 220 lb (George, 2026-12-05). The frame is sized
for the largest; the model checks both ends.

| Driver                 | Helmet to hoop line (FSAE ≥ 50 mm) | Helmet below main hoop top | Feet short of bulkhead |
| ---------------------- | ---------------------------------- | -------------------------- | ---------------------- |
| 5'7" (1702 mm), 91 kg  | ~136 mm                            | ~274 mm                    | ~292 mm                |
| 6'2" (1880 mm), 100 kg | ~64 mm                             | ~184 mm                    | ~188 mm                |

- **The 6'2" driver now clears the helmet line by ~64 mm** (FSAE ≥ 50). Moving the seat forward of
  the main hoop cost headroom, so the main hoop rose to 1210 mm. There is no room left to lower the
  hoops.
- **Pedal box slides ~100 mm** on a floor plate to cover the leg-length range; swappable seat foam
  covers torso height and width.
- **Cockpit width:** sized for a ~450 mm hip space (the 220 lb driver); side pods need a ~830 mm
  wide frame at the hoops.
- Still estimates from stature. Shoulder width at the main hoop and knee clearance under the
  steering wheel need a tall driver's real measurements.

## Not modelled yet

FSAE tube sizes and proper hoop bracing, real suspension kinematics (pickups are illustrative), the
battery containers, wiring routes, body panels, and anything inside the HV box.
