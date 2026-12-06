# Rolling-chassis packaging prototype (draft 2)

A **layout model**, not an engineered frame. Draft 1 (2026-12-06) placed the chosen parts from the
component write-ups; draft 2 adds aero ([aero-options.md](../aero-options.md)) and a 1750 mm
wheelbase. It checks that they fit together and estimates mass, weight distribution and CG height.
Tube sizes, frame nodes and suspension points are still placeholders for spec Phase 2 (frame FEA,
kinematics).

```bash
~/.venvs/cadquery/bin/python chassis.py   # writes out/*.step, *.png (and *.stl, not committed)
```

![side_pods, floor aero](out/proto-chassis-side_pods-floor.png)

![side_pods, with optional wings](out/proto-chassis-side_pods-full.png)

## Inputs

| Item             | Value                                                                                  | Source                   |
| ---------------- | -------------------------------------------------------------------------------------- | ------------------------ |
| Wheelbase, track | 1750 mm; 1250 front / 1200 rear                                                        | Spec R3                  |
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

**Main hoop braces (draft 2):** attached 100 mm below the hoop top and landing on the upper rear
rail at x = 1560 mm, 704 mm long at 35° to the hoop (FS 2026 T 3.11: attach within 160 mm of the
top, ≥ 30°, straight, foot triangulated back to the hoop). Draft 1 ran them to the rear bulkhead at
x = 1950 mm, which made the rear section tall and long and was not required.

## Results (draft 2, side pods)

The rear-stack battery layout is dropped: it was 40/60 against 48/52 for side pods. With-driver
figures use the largest driver (6'2", 100 kg).

| Aero package                                            | Car mass | With driver | Front/rear (with driver) | CG height |
| ------------------------------------------------------- | -------- | ----------- | ------------------------ | --------- |
| **floor**: nose, side-pod fairings, undertray, diffuser | ~315 kg  | ~415 kg     | **51/49**                | ~308 mm   |
| **full**: floor + optional front and rear wings         | ~327 kg  | ~427 kg     | **51/49**                | ~315 mm   |

Every aero device sits inside the FS 2026 T 8 envelope (checked from the model's bounding boxes):
front wing 610 mm ahead of the front tires (limit 700) and under 250 mm; rear wing top at 1095 mm
(limit 1100), 240 mm behind the rear tires (limit 250) and inboard of them; undertray 40 mm off the
ground (limit 30).

## What it shows

- **Side pods still win on balance:** 48/52 with the driver, against 40/60 for the rear stack.
- **Car mass is ~315 kg with the floor package, over the R4 target (≤ 300 kg).** Draft 1 was ~304 kg
  before bodywork and undertray. Draft 0's ~268 kg left out brakes, dampers, steering, pedals, seat,
  firewalls and the HV and cooling parts. The frame (~36 kg) and the wheel and tire masses (~9 kg
  per corner) are estimates; FEA-sized tubes are the place to win the last few kilograms.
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
| 5'7" (1702 mm), 91 kg  | ~125 mm                            | ~218 mm                    | ~292 mm                |
| 6'2" (1880 mm), 100 kg | ~67 mm                             | ~136 mm                    | ~188 mm                |

- **The 6'2" driver clears the helmet line by ~67 mm** (FSAE ≥ 50). The hoop line is the rollover
  "roof": upside down, the hoops touch the ground, so the helmet must sit under the line joining
  their tops.
- **Seat reclined to 28°** (was 14°) and moved 135 mm forward; the front bulkhead moved forward to
  match. This lowered the helmet enough for the **main hoop to drop 110 mm to 1100 mm** (1080 mm is
  the minimum for the 6'2" driver; 20 mm is kept as margin for the stature-based estimates).
- **Front hoop top raised to 700 mm** so it is at least as high as the steering-wheel top (it was
  ~45 mm short).
- **Pedal box slides ~100 mm** on a floor plate to cover the leg-length range; swappable seat foam
  covers torso height and width.
- **Cockpit width:** sized for a ~450 mm hip space (the 220 lb driver); side pods need a ~830 mm
  wide frame at the hoops.
- Still estimates from stature. Shoulder width at the main hoop and knee clearance under the
  steering wheel need a tall driver's real measurements.

## Not modelled yet

FSAE tube sizes and proper hoop bracing, real suspension kinematics (pickups are illustrative), the
battery containers, wiring routes, body panels, and anything inside the HV box.
