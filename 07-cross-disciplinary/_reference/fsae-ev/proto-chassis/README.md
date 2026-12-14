# Rolling-chassis packaging prototype (draft 3)

> **2026-12-06: this model is the single-seat track car (drafts 1–3).** The project has moved to a
> two-seat road car with a centred battery ([design-spec.md §1](../design-spec.md)). The methods and
> tools here carry over; the geometry will be reworked.

## Two-seat roadster: packaging draft 3 (`road_layout.py`)

George, 2026-12-06: road car, two adult seats side by side, battery on the centreline, upright
seating "like the evija or vantage", "closer to the evija spiritually", roadster, 200 mi range floor
(300 if possible). `road_layout.py` (out/road-two-seat.png) is a layout sketch: outline frame, body
drawn as an outline, masses mostly estimates. `ARCH = "front"` keeps draft 2 (long Aston-style nose,
cabin set back).

|                                | Draft 3 (`ARCH = "mid"`)         | Lotus Evija            | Aston Martin Vantage  |
| ------------------------------ | -------------------------------- | ---------------------- | --------------------- |
| Length x width (body) x height | 4.46 x 1.95 x ~1.29 m (hoop)     | 4.46 x 2.00 x 1.12 m   | ~4.47 x 1.94 x 1.27 m |
| Wheelbase, tracks              | 2,794 mm; 1,620 / 1,620 mm       | not published          | ~2,704 mm             |
| Battery                        | 10 Tesla modules, 53 kWh, 250 kg |                        |                       |
| Mass, no occupants (est.)      | ~690 kg, F/R 44/56               | ~1,680 kg (one source) | ~1,600 kg+            |
| With driver                    | ~790 kg, CG ~383 mm              |                        |                       |

- **Cab-forward:** footwells right behind the front wheels' swept path; 860 mm front overhang.
- **Battery:** 4 modules on edge in a 190 mm tunnel between the seats, 6 lying flat (3 layers x 2,
  long side across the car) in a bay behind the seat backs. ~300 mi mixed / ~190 mi at 70 mph (est.,
  design-spec D14).
- **Seating:** 22° seat back, hip 260 mm above the heel, knees bent; a 6'2" occupant's head top at
  ~1,226 mm puts the rollover hoop at ~1,290 mm. Evija-low (1.12 m) would need reclined seating.
- **Rear:** a Tesla Model S small drive unit on the rear axle (D2; size and ~75 kg mass est.),
  luggage space behind it; HV box and charger in the nose. Car ~730 kg est., F/R 43/57.
- **Wheels:** 205/45R17 on 4x100 ND hubs (est.).
- Remaining overlaps are modelling artifacts (occupants in seats, a straight steering column).

### Range and performance budget (`road_budget.py`)

First-order estimates from the draft-3 masses: road load (CdA 0.65 m², Crr 0.011, 300 W accessories)
over 85% battery-to-wheel efficiency, 90% of the 53 kWh pack usable. All inputs are estimates.

| Driving                        | Wh/mi | Range, driver / two adults |
| ------------------------------ | ----- | -------------------------- |
| City, stop-and-go (60% regen)  | 140   | 341 / 314 mi               |
| Mixed: 70% city, 30% at 65 mph | 165   | 289 / 272 mi               |
| Steady 65 mph                  | 225   | 212 / 207 mi               |
| Steady 70 mph                  | 252   | 189 / 185 mi               |
| Steady 75 mph                  | 282   | 169 / 166 mi               |

- **SF–Healdsburg round trip** (~140 mi at 68 mph, two adults): ~35 kWh, ~28% left.
- **Power:** the small drive unit's 180 kW is rated at ~400 V; at 228 V, ~103 kW (assumes power
  scales with voltage). The pack can supply ~171 kW at 750 A.
- **0–60 mph:** ~4.8 s with a driver, launch traction-limited at ~0.66 g (rear-drive, 57% rear).
- **AC charge** 10–100% at 6.6 kW: ~8 h.

### 16 modules (~365 V) and a first stress check (`road_fea.py`)

George, 2026-12-06: leaning to the higher-voltage pack for donor accessories and charging. 16 Tesla
modules in series is the Model S's own 96s layout (~297–403 V), the window the Model S drive unit,
charger and DC-DC (and Webasto/Sanden aftermarket parts) are built for (road-car-research.md).
Packed as 8 on edge in a 363 mm tunnel + 8 flat, 4 high, behind the seats: wheelbase unchanged
(2,808 mm), frame 1,673 mm wide at the cockpit, ~881 kg without occupants (est.), F/R 44/56. Budget:
~421 mi mixed, ~293 mi at 70 mph, SF–Healdsburg round trip leaves ~53%, ~164 kW, 0–60 ~4.4 s
(estimates).

**First stress check of the outline frame: it fails.** `road_fea.py` solves road_layout's outline
frame as a beam frame (masses lumped at nodes, wheel loads at the suspension-box nodes standing in
for the ND subframe mounts, inertia relief) for 3 g bump, 1.2 g cornering, 1.2 g braking and 0.9 g +
0.9 g. Even after stepping tubes up to 44.45 × 3.05 mm: torsion ~1,500 N·m/° and six tubes still
over the 180 MPa weld limit, with ~119 kg of tube. The worst are (1) the 1.6 m tunnel top rails
carrying the eight tunnel modules unsupported, and (2) the rear box between the battery bay and the
rear axle. That is a topology problem, not tube size: the next frame needs a structural battery
enclosure (tunnel and rear bay as triangulated boxes with cross-members), a rear box triangulated
around the measured ND subframe mounts, and triangulated sills. As with the track car, every load
point gets a node.

### Frame v3: braced ends, battery serviceable from above

George, 2026-12-06: the battery has to be home-serviceable without losing stiffness. A twist map of
frame v2 (rotation along the car under a 1,000 N·m couple) showed the flex at the ends, not in the
sills: ~31% of the twist in the 0.43 m front box, ~20% between the battery bay and the rear mounts,
and the tunnel poorly tied to the cowl. Box sills added only ~10% for ~30 kg. Bracing the ends and
joints instead (X's in the front box faces, struts from the damper tops to the cowl hoop, the tunnel
tied into the cowl and main hoop, the bay into the rear box) roughly doubles torsional stiffness,
and then the battery tunnel and rear bay need **no top cross members**: modules lift out from above
under plain, non-structural lids (~25 kg each, no car lift).

| Variant (each re-sized to pass)     | Tube                                             | Torsion            | Peak           |
| ----------------------------------- | ------------------------------------------------ | ------------------ | -------------- |
| v2, welded battery tops             | 129 kg                                           | ~1,970 N·m/°       | 179 MPa        |
| v2, tops removed                    | —                                                | ~1,530 N·m/°       | fails 3 g bump |
| v2 + box sills, welded tops         | 158–161 kg                                       | ~2,150–2,210 N·m/° | 179 MPa        |
| **v3: braced ends, tops open**      | **138 kg** (~172 kg with nodes/gussets/brackets) | **~3,750 N·m/°**   | **158 MPa**    |
| v3 with welded tops (for reference) | 144 kg                                           | ~4,600 N·m/°       | 173 MPa        |

Car without occupants ~918 kg (est.).

### Frame v4: first crash pass (D20, 2026-12-06)

Layout: body 1,860 mm wide (R16, no wider than a Lexus NX), rear overhang +275 mm, cockpit
clearances trimmed 10–20 mm a side, HV box and charger moved behind the front axle above the
crossmember (out of the front crush zone). Frame: straight front and rear main rails at floor level
(nose to the s1 floor station; tail to the rear-bay bulkhead), 150 mm box sills, sill-to-tunnel ties
under the seats, a cowl bulkhead X and a bulkhead between the drive unit and the rear battery stack.

`crash.py`: first-order energy budgets, then a static check that the frame behind each crush zone
carries k x the mean crush force (full rigid-body inertia relief; the earlier version balanced force
only, which put false reactions at the rear mounts), and a sizing pass to the lightest tube that's
strong enough. Not a crash simulation.

| Case                                                           | Energy | Crush length | Mean force | Mean decel |
| -------------------------------------------------------------- | ------ | ------------ | ---------- | ---------- |
| Front, 56 km/h rigid wall                                      | 135 kJ | 800 mm       | 225 kN     | ~21 g      |
| Rear, 80 km/h 1,368 kg barrier                                 | 152 kJ | 645 mm       | 314 kN     | ~29 g      |
| Side, 54 km/h 1,500 kg barrier (50% to the barrier face, est.) | 36 kJ  | 244 mm       | 197 kN     | ~18 g      |
| Side, 32 km/h pole                                             | 44 kJ  | 244 mm       | 242 kN     | ~22 g      |

| Sizing criterion                             | Tube   | With nodes (+25%) | Torsion       | Car (est.) | Range mixed / 70 mph |
| -------------------------------------------- | ------ | ----------------- | ------------- | ---------- | -------------------- |
| v4 geometry, driving loads only              | 185 kg | 231 kg            | ~10,800 N·m/° | —          | —                    |
| 1.2x mean, plastic reserve (387 MPa elastic) | 247 kg | 308 kg            | ~17,600 N·m/° | ~1,054 kg  | ~384 / 282 mi        |
| 1.5x mean, first yield (305 MPa)             | 316 kg | 395 kg            | ~26,200 N·m/° | ~1,142 kg  | ~367 / 277 mi        |

Open: the largest crash tubes (89–127 mm, in the tunnel walls and the tunnel-to-hoop joint) pass
through battery modules, and floor tubes sit on node lines at floor height under the modules. Next
pass: tunnel walls as plate or rectangular sections, floor members below the floor plane, and the
inner sill rail clear of the seats.

### Drive layout: rear first (George, 2026-12-06)

- **All 16 modules behind the seats** (tunnel removed): either a 3,120 mm wheelbase (4 high) or an
  817 mm-tall stack (8 high), and the car goes tail-heavy at 34–36 / 64–66 F/R (current split:
  43/57). Not adopted.
- **Four motors like the Evija:** the 16-module pack can deliver ~274 kW for 10 s (750 A), which one
  Model S small drive unit (~164 kW at 365 V, est.) already uses most of; the ND front hubs aren't
  driven; four inverters and torque vectoring add mass, cost and software. Not adopted.
- **Front drive later, if wanted:** custom driven front uprights on the ND front subframe (keeps ND
  arms, rack, brakes; hub bearing ideally OEM), a dual-motor Model S front end (heavy, wider track),
  or another donor's driven double-wishbone front. A front drive unit would sit at/ahead of the
  front axle (+75–85 kg, F/R toward ~47/53, est.).

### Frame v2 (`road_frame.py`): braced around the ND mounts and the battery

Every load point is a node. The MX-5 ND subframe mounts (front crossmember C/E/F, rear crossmember
J/K/N) and damper tops (D, L) come from the ND Bodyshop Manual underbody dimensions (George's MGSS
pass; numbers only), placed relative to each axle so the ND subframes keep their geometry. The
battery enclosure is structure (braced tunnel box, cage around the rear stack); sills, A-pillar
hoop, main hoop and roof rails close the cockpit. Loads: vertical through the damper tops, lateral
and longitudinal through the crossmember mounts; masses spread over the nearest nodes.

|                                                                 | Outline frame                            | Frame v2                                               |
| --------------------------------------------------------------- | ---------------------------------------- | ------------------------------------------------------ |
| Stress cases (3 g bump, 1.2 g corner, 1.2 g brake, 0.9 + 0.9 g) | fail (six tubes > 180 MPa at 44 mm tube) | **pass** (peak 179 MPa)                                |
| Tube mass                                                       | ~119 kg                                  | 130 kg (~163 kg with 25% for nodes, gussets, brackets) |
| Torsional stiffness                                             | ~1,500 N·m/°                             | ~2,070 N·m/°                                           |
| Car without occupants (est.)                                    | 881 kg                                   | ~909 kg                                                |

Torsion is still low for a road car; the next pass adds diagonal bracing in the sill and roof-rail
planes and checks crash load paths. Estimates: the ND datum's height above ground and the front
axle's position along the ND chain are read off the drawings (check on a donor). Not a crash
analysis.

A **layout model**, not an engineered frame. Draft 1 (2026-12-06) placed the chosen parts from the
component write-ups; draft 2 adds aero ([aero-options.md](../aero-options.md)) and a 1750 mm
wheelbase; draft 3 (2026-12-06) adds suspension kinematics and re-sizes the frame for the real
suspension loads. It checks that the parts fit, estimates mass, weight distribution and CG height,
and exports the frame for Onshape.

```bash
PY=~/.venvs/cadquery/bin/python
$PY suspension.py        # hard points, kinematics, link loads -> out/suspension.png (--tune re-optimises)
$PY frame_fea.py         # frame stress analysis and tube sizing
$PY lighten.py           # greedy removal of optional members (slow, ~7 min)
$PY chassis.py           # writes out/*.step, *.png (and *.stl, not committed)
$PY onshape_export.py    # out/onshape/: FeatureScript frame feature, cut list, nodes, frame STEP
$PY onshape_push.py      # creates the Onshape document (7 API calls; see Onshape below)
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
| Frame            | FEA-sized tube, ~63 kg incl. 25% for nodes and brackets                                | Estimate                 |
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

## Results (draft 3, side pods)

The rear-stack battery layout is dropped: it was 40/60 against 50/50 for side pods. With-driver
figures use the largest driver (6'2", 100 kg).

| Aero package                                            | Car mass | With driver | Front/rear (with driver) | CG height |
| ------------------------------------------------------- | -------- | ----------- | ------------------------ | --------- |
| **floor**: nose, side-pod fairings, undertray, diffuser | ~342 kg  | ~442 kg     | **51/49**                | ~318 mm   |
| **full**: floor + optional front and rear wings         | ~354 kg  | ~454 kg     | **51/49**                | ~325 mm   |

Every aero device sits inside the FS 2026 T 8 envelope (checked from the model's bounding boxes):
front wing 610 mm ahead of the front tires (limit 700) and under 250 mm; rear wing top at 1095 mm
(limit 1100), 240 mm behind the rear tires (limit 250) and inboard of them; undertray 40 mm off the
ground (limit 30).

## What it shows

- **Side pods still win on balance:** 51/49 with the driver, against 40/60 for the rear stack.
- **Car mass is ~341 kg with the floor package, over the R4 target (≤ 300 kg),** and the frame is
  not where the gap closes: at rule-minimum tube sizes it is already ~49.5 kg of tube, because the
  car is long (1750 mm wheelbase) and wide (side pods, ~830 mm at the hoops). The real levers are
  layout-level: the 100 kg of Tesla modules, the side-pod width, and the wheelbase. The 25% node
  allowance and the wheel and tire masses (~9 kg per corner) are estimates.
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
| 5'7" (1702 mm), 91 kg  | ~115 mm                            | ~208 mm                    | ~292 mm                |
| 6'2" (1880 mm), 100 kg | ~57 mm                             | ~126 mm                    | ~188 mm                |

- **The 6'2" driver clears the helmet line by ~57 mm** (FSAE ≥ 50); the seat sits 10 mm up to clear
  the floor diagonals (below). The hoop line is the rollover "roof": upside down, the hoops touch
  the ground, so the helmet must sit under the line joining their tops.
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

## Suspension (draft 3, [suspension.py](suspension.py))

![suspension kinematics](out/suspension.png)

Unequal-length double wishbones with pushrods to rockers, all four corners. The solver holds the
upright (a rigid body) on its two A-arms and tie rod (or rear toe link) and moves it through ±30 mm
of wheel travel and ±30 mm of rack travel. The inboard heights, upper-arm inboard width and tie-rod
inner point were tuned to spec §5's targets.

| Corner | Roll centre | Camber gain / roll recovered | Bump steer, ±30 mm | KPI / caster / scrub / trail | Pushrod ratio |
| ------ | ----------- | ---------------------------- | ------------------ | ---------------------------- | ------------- |
| Front  | 35 mm       | −1.4° per 25 mm bump / 60%   | 0.07°              | 4.9° / 4.0° / 56 mm / 8 mm   | 0.77          |
| Rear   | 55 mm       | −1.1° per 25 mm bump / 48%   | < 0.01°            | 5.0° / 1.9° / 52 mm / 5 mm   | 0.73          |

- **Static camber** −1.5° front, −1.0° rear; set at alignment.
- **Steering:** ~20–24% Ackermann (spec: between parallel and full). The tie-rod inner pivots sit at
  y ±340 mm, so the rack needs ~680 mm pivot to pivot or rack-end extensions: confirm with Kaz.
- **Springs:** for 3.0 / 3.2 Hz ride (est. FSAE-typical without big aero), wheel rates of ~46 / 55
  N/mm (~260 / 315 lb/in springs at 1:1 damper-to-wheel motion, rocker ratio ~1.3–1.4). Roll
  gradient on springs alone ~0.7°/g, so anti-roll bars stay optional.
- **Rear clearances:** pushrod 63 mm and arms over 100 mm from the halfshaft axis.
- **The upright geometry is a target:** ball joints at 120/375 mm (front) and 140/380 mm (rear)
  above the ground, 60–82 mm inboard of the wheel centre plane, steering arm 70 mm ahead of the
  axle. The outsourced or Pegasus upright has to match it, or the tuning re-runs on the real part
  (`suspension.py --tune`).

**Link loads** (contact-patch loads through the six links; 441 kg car with driver, CG 314 mm, half
the lateral transfer on each axle):

| Case                            | Largest link load, front | Largest link load, rear |
| ------------------------------- | ------------------------ | ----------------------- |
| 3 g bump                        | pushrod −4.3 kN          | pushrod −3.8 kN         |
| 1.5 g cornering                 | lower front leg +4.9 kN  | lower front leg +4.7 kN |
| 1.5 g braking                   | lower front leg +3.0 kN  | lower front leg +1.6 kN |
| 1.2 g braking + 1.2 g cornering | lower front leg +6.6 kN  | lower front leg +5.0 kN |
| 0.8 g drive                     | —                        | toe link +1.8 kN        |

These size the rod ends, the arm tubes and the pickup brackets (not done yet).

## Frame stress analysis (second pass, 2026-12-06)

[frame_fea.py](frame_fea.py) is a beam-element solver (validated against a textbook cantilever) over
the frame nodes in `chassis.py`. Tubes start at the FS 2026 minimums (T 3.2, Table 4, all 1.0" OD):
hoops and shoulder bar 2.41 mm wall, impact structure, bulkhead, hoop braces and harness-bar bracing
1.65 mm, everything else 1.25 mm. `size_frame()` then steps a member up only where a joint exceeds
the 180 MPa welded yield (T 3.2.4). The solver is sparse now (~6 s per full run).

**How FS 2026 judges a tube frame:** by those minimum sizes and the required layouts, documented in
the SES, not by frame load cases. Checked at layout level: upper side-impact member 240–320 mm above
the floor (T 3.15.1); hoops near vertical (T 3.9, T 3.10); bulkhead triangulated back to the front
hoop (T 3.14); main hoop braces within 160 mm of the top at ≥ 30° (T 3.11, 40 mm and 33°);
shoulder-harness mounts 204 mm apart (T 5.5.4, 180–230); batteries inside the side-impact structure.

The second pass replaces the first pass's lumped-mass cases with the **suspension loads**: each
corner's six link forces go into the frame at the pickups, balanced by the inertia of 374 kg of
sprung mass (inertia relief; a 3-2-1 support takes only a residual of < 1 kN·m).

| Case                                                            | Worst joint |
| --------------------------------------------------------------- | ----------- |
| Harness: 13 kN forward per shoulder mount, 0–20° down (T 4.5.3) | 176 MPa     |
| Torsion: 1000 Nm, rear pickups fixed                            | ~3,870 Nm/° |
| 3 g bump                                                        | 173 MPa     |
| 1.5 g cornering                                                 | 110 MPa     |
| 1.5 g braking                                                   | 112 MPa     |
| 1.2 g braking + 1.2 g cornering                                 | 155 MPa     |
| 0.8 g drive                                                     | 134 MPa     |

All under the 180 MPa welded yield.

**What changed in the frame:**

- **Every wishbone leg and rocker lands on a node.** The first try put the front pickups mid-rail;
  bending pushed the front box to 31.75 × 3.05 mm tube and the frame to ~69 kg. The front box now
  has three stations (x = −200, 0, +200 mm) with verticals and Warren diagonals; its lower rails
  rise to 95 mm and its upper rails stand 50 mm outboard, to meet the arms.
- **Rocker towers:** a three-tube tripod at each end carries the rocker pivot.
- **Rear box:** lower rails raised to 135 mm and the verticals split at 353 mm, so the rear arms
  also land on nodes; the side diagonals were re-routed to clear the halfshafts.
- **Lighter harness bay** ([lighten.py](lighten.py)): Table 4 puts only the harness bar and its
  bracing in the 1.65 mm class, so the rest of the truss behind the seat dropped to 1.25 mm. A
  greedy search then removed seven optional members (truss tubes and the floor cross on the harness
  line) with every case still passing; the rear box was not a candidate, since it carries the motor,
  diff and chain loads the model does not have.
- **Cockpit floor triangulated** (George, 2026-12-06): one diagonal per floor bay, zig-zag from the
  front hoop to the main hoop (`DIAG` in chassis.py). Without them the two floor bays carried shear
  by bending and held the frame's most-stressed tubes (159–174 MPa in braking + cornering); with
  them those tubes drop to 22–91 MPa, and re-sizing pays for the diagonals (50.4 vs 50.5 kg).
  Torsion barely moves (3,850 vs 3,831 Nm/°): the floor isn't the torsion path. The seat, the
  side-pod modules and the shoulder-harness bar go up 10 mm (`SEAT_RAISE`) so the seat and module
  trays clear the tubes; the side firewalls need a notch where the diagonals cross.

**Mass:** 50.0 kg of tube, **~63 kg** with 25% for nodes, gussets and brackets (first pass ~60 kg on
placeholder loads). Sizing adds only ~1 kg over the rule minimums; the rest is tube length (~51 m).

**Limits:** linear, rigid welded joints, no buckling check, pickup-bracket offsets and the rocker
pivot geometry simplified (the pushrod force goes into the tower node), drivetrain mounting loads
not modelled, lumped masses. Not an SES.

## Cooling scoop (draft 3)

George asked for an F1-style roll-hoop scoop (2026-12-06). The side pods are full of battery
modules, so a side-pod radiator duct competes with them; the scoop feeds the radiator from above
instead (`COOLING = "scoop"` in chassis.py; `"pod"` restores the old layout).

- **Mouth** 170 × 105 mm (~0.018 m²), 40 mm behind the main hoop, from 975 to 1080 mm: above the
  6'2" helmet top (~974 mm), below the hoop's top tube, and under 1.1 m. FS 2026 T 8.2.1 limits aero
  devices behind the head restraint to 1.1 m; whether tech treats a cooling scoop as one is
  unconfirmed, so it's kept under the limit.
- **Duct** down the centre of the harness truss (the truss planes are at y = ±102–150 mm, which caps
  the mouth width at ~190 mm) to a **radiator laid over the motor** at 35°, 300 × 170 mm core. The
  duct clears the frame by 31 mm and the helmet by 57 mm; the radiator sits 14 mm off the frame
  (mounting) and 68 mm above the motor.
- **Mass and CG:** +1.2 kg (composite scoop and duct); the 4 kg radiator moves up ~380 mm. The car
  goes to 342 kg / 442 kg with driver, CG ~318 mm with driver (from 314).
- **Airflow (est.):** ~2 kW to reject (hv-systems-options.md) needs ~86 L/s of air at a 20 K rise.
  At 50 km/h the mouth delivers ~74–124 L/s for an inlet velocity ratio of 0.3–0.5, so ram air is
  about enough at autocross speed in clean air; the mouth sits partly in the helmet's wake, so the
  radiator **keeps its fan**, which also covers the grid queue. Ram pressure at 50 km/h is ~116 Pa.

## Hoops

**Main hoop top narrowed** from 520 to 300 mm across (George, 2026-12-06). The legs now lean in
above the shoulder-harness bar; at helmet height they sit 96 mm outside the 6'2" helmet (was 166).
Every case still passes; tube mass 50.0 kg (−0.35), torsion 3,874 Nm/° (+1%). The front hoop stays
440 mm across: narrowing it to 300 mm put its braces from the bulkhead into the driver's legs.

**Tube size is already the lightest legal.** FS 2026 Table 4 sets hoop tubing by area (≥ 173 mm²)
and second moment (≥ 11,320 mm⁴) with a 2.0 mm minimum wall; steel mass per metre follows area, so
nothing legal is lighter than 25.4 × 2.41 mm (1.37 kg/m). The hoop top sees only ~36–39 MPa: the
rule sizes it, not the loads.

## Bolt-on closed-wheel body (track days)

George, 2026-12-06: the car stays open-wheel for autocross (FS and FSAE require open wheels) and
gets a bolt-on body that covers the wheels for track days that bar open-wheel cars
(`BODY = "closed"`; render `out/proto-chassis-side_pods-floor-closed.png`).

- **Fenders:** an arch over the top half of each tire plus an outer wall down to the floor, so each
  wheel is covered in plan and side view; 45 mm radial gap for bump travel. Panels join the front
  fenders to the nose and side pods, and the side pods to the rear fenders.
- **Size:** 1,490 mm wide (from 1,430), 2.4 m² of skin. **~7.6 kg** in ~2 mm fibreglass with 25% for
  stays and quick-release mounts (est.); carbon roughly halves it. Car 349 kg / 449 kg with driver,
  CG 319 mm.
- **Fit:** clears the frame, suspension, wheels and driver. **Front steering lock:** at an assumed
  25° the front tire's inner corner reaches ~7 mm past the fender's inner lip, which has to stop at
  y ≈ 432 mm to clear the front-box rail; limit lock to ~23° or give that lip a flexible edge.
- **Mounting:** stays from frame nodes (front box upper rail and rocker towers; rear box upper
  rails). Not modelled yet.
- **Whether it helps:** each organizer decides what counts as open-wheel and whether it takes a
  purpose-built race car at all. Ask the target track before building it.

## Roll-hoop tube size vs SCCA rules

Checked against the SCCA Time Trials safety rules (2026-12-06). The car is ~755 lb without driver.

| Rule                                                                       | Minimum for this car | Here                        |
| -------------------------------------------------------------------------- | -------------------- | --------------------------- |
| FS 2026 Table 4 (hoops)                                                    | 173 mm², 11,320 mm⁴  | 25.4 × 2.41 (≈1.0 × 0.095") |
| TT Safety Level 3 roll cage, "up to 1,000 lbs" (motorsport-built cars)     | 1.00 × 0.060"        | exceeded                    |
| TT Safety Level 2 roll bar, "up to 1,500 lbs" (hoop, braces and diagonals) | 1.25 × 0.090"        | not met: **+3.7 kg**        |
| GCR appendix copy, formula cars under 1,700 lbs (mild steel)               | 1.50 × 0.095"        | not met: **+6.7 kg**        |

Not adopted: both larger sizes cost more than the 1.5–2 kg George set as the limit (2026-12-06), and
the Level 3 table, which is written for motorsport-built cars, is already exceeded. Revisit if a
track or class asks for a specific size.

## Onshape

**Single-seat racer (current, 2026-12-13):**
[07-011 single-seat racer](https://cad.onshape.com/documents/81f83c6d632e8c47b3496463/w/5d93687999c755c33cdcc3cb/e/718b8ce78b7bf995db1f8748)
(public). [single_onshape.py](single_onshape.py) reads `out/single-frame.json` (frame v5.3, layout
B-V, 4 mm bay tray) and writes `out/onshape-single/single_frame.fs`, one Feature Studio with two
features: **07-011 frame tubes** (186 tubes at their sized OD and wall; filter by size or show
centrelines only) and **07-011 packaging** (the layout's 23 blocks: wheels, ND crossmember and rear
subframe envelopes, drive unit, HV box, radiator, crash box and plate, driver, seat, pack and tray;
filter by group). The block sizes are the layout's estimates, not supplier CAD. Creating the
document cost 8 API calls; `--dry-run` writes the file with none. After a model change, paste the
regenerated file into the Feature Studio by hand.

**Earlier FSAE frame (2026-12-06, superseded):**
[07-011 FSAE EV frame](https://cad.onshape.com/documents/d43d36bdb5fcf6640bcc3741/w/725c106a287ad1d324f4eb82/e/700c2dada11d1ceb0bb003ce)
(public: the free plan makes every document public).

[onshape_export.py](onshape_export.py) writes `out/onshape/`: `frame_centrelines.fs`, a
FeatureScript feature **07-011 frame tubes** that builds every tube as a hollow cylinder at its
sized OD and wall (or only the centrelines, optionally one tube size), plus `nodes.csv`,
`cut_list.csv` and `frame.step`. [onshape_push.py](onshape_push.py) creates the document from it.

**API budget:** the free plan allows 2,500 API requests a year, shared by every key on the account.
The push makes 7 calls (create the document, list elements, create the Feature Studio, read its
version header, write the feature, read its microversion, add the feature) and logs each one to
`~/.config/onshape/usage.log`. After a model change, update the Feature Studio by hand (paste the
new `frame_centrelines.fs`) rather than re-pushing, which would create a second document.

The FeatureScript is generated; change the Python model and re-export rather than editing it.

## Not modelled yet

Pickup brackets, rod ends and arm tubes; the uprights themselves; drivetrain mounting loads (motor,
diff, chain tension); buckling; the battery containers; wiring routes; body panels; and anything
inside the HV box. The diffuser panel needs a relief where the rear lower arms pass through it
(clash check, ~3 cm³ overlap).

## HVAC and air bags (R17, D21), 2026-12-07

Space reserved in `road_layout.py` (`cabin_systems()`) for MX-5 ND donor parts, arranged as in the
ND: A/C unit (evaporator + heater core) under the scuttle ahead of the passenger, blower outboard of
it, air distribution unit on the centreline over the tunnel, passenger air bag in the dash top, SAS
air bag control module behind the seats (centre back panel), two crash zone sensors at the front
bumper corners, side air bag sensors in the sills, ND seats with side air bags and pre-tensioner
belts, ND steering wheel with air bag. Electric-drive parts in the front bay: HV electric A/C
compressor and HV coolant heater (donors TBD); condenser in the nose. Sizes and masses are estimates
(~52 kg added in all). No clashes with occupants, battery, glass or frame, except the steering
column meeting its own bracket (intended).

Frame: a cross-car dash beam (nodes `dash`, `dash_c`) behind the windscreen base, tied to the
A-pillar braces, with struts from the tunnel walls to `t1_hi`. Re-run:

|                                       | Tube   | Torsion (N·m/°) | Crash cases |
| ------------------------------------- | ------ | --------------- | ----------- |
| driving loads only                    | 189 kg | 10,927          | n/a         |
| crash-sized, 1.2× mean force, 387 MPa | 242 kg | 17,514          | all hold    |
| crash-sized, 1.5× mean force, 305 MPa | 312 kg | 27,366          | all hold    |

Open: air bag deployment timing is unvalidated (D21). (The first tunnel row under the HVAC unit is
resolved below.)

## Every battery module lifts out from above (D21 option A), 2026-12-07

George: "Front batteries should be easily accessible"; he chose option A. The four tunnel modules
under the scuttle, HVAC unit and dash beam move to the rear stack:

- **Tunnel:** one row of 4 modules on edge between the seats (x 1,124–1,790), under the console.
- **Rear stack:** 12 modules lying flat, 2 rows x 3 layers (was 1 row x 4 layers), top at z 393.
- **Wheelbase** 2,808 -> 3,120 mm; **overall length** ~5,054 mm (body kept 470 mm behind the frame
  end). Car without occupants ~1,150 kg with the crash-sized frame (est., below), F/R ~41/59.
- **Lift-out check** (`liftpath.py`: each module's footprint swept 450 mm up against every part and
  frame tube): all 16 clear. Rear-stack modules come out top layer first.

Frame changes: the rear-bay top rail runs at z 650 outboard of the module ends (a 3-layer stack top
put it at z 424, and the rear crush load kinked down into it); a mid-bay station `bm` between the
two rows (side posts, Warren diagonals, a floor tie under the 10 mm row gap); the `bc_hi-rk_hi`
brace, which ran over the stack, removed.

|                                       | Tube   | Torsion (N·m/°) | Crash cases |
| ------------------------------------- | ------ | --------------- | ----------- |
| driving loads only                    | 199 kg | 6,086           | n/a         |
| crash-sized, 1.2× mean force, 387 MPa | 262 kg | 12,962          | all hold    |
| crash-sized, 1.5× mean force, 305 MPa | 329 kg | 20,914          | all hold    |

The rear crush load first yielded the upper rear rail at the 1.5× check: the rail jogs ~280 mm
inward from the bay side wall (y 746) to the rear box top (y 470). A cross member at `bb_hi`, behind
the stack (30 mm aft of `bb_lo` so a ~64 mm tube clears the stack in plan), balances that jog.
Compared with R17: +20 kg of tube at the 1.2× target, +17 kg at 1.5×; driving-load torsion is lower
(no top cross members over the longer bay), crash-sized torsion 13,000–21,000 N·m/°. A bolt-in X
over the bay (`BAY_LID_BRACE=1`, an experiment) adds stiffness; not adopted.

**Range with the real frame mass.** The layout had been counting the frame from its outline tube
length (~130 kg); it now uses the crash-sized FEA frame (`FRAME_KG`, 1.2×: 269 kg tube after the
clash fixes below, + 25% = 337 kg). Car without occupants ~1,150 kg (est.):

|                                  | driver only | two adults |
| -------------------------------- | ----------- | ---------- |
| mixed (70% city / 30% at 65 mph) | 365 mi      | 348 mi     |
| steady 70 mph                    | 276 mi      | 271 mi     |
| 0–60 mph                         | ~4.7 s      |            |

At the 1.5× sizing (412 kg frame): mixed 352/336 mi, 70 mph 272/267 mi. All estimates.

**Frame tubes vs parts** (`frameclash.py`: every member at its crash-sized diameter against every
layout part). Fixed:

- front tyres: struts D–cowl_mid and E–cowl_lo ran through them; now D–cowl_hi only and E–fr_cowl;
- rear tyres: bb_lo–L and bb_lo–rk_hi; now from the inboard rail node rr_bb;
- drive unit: the rear-box floor X (rk_lo–rn_lo) is now in the top plane (rk_hi–rn_hi);
- tunnel modules: station t1 moved 30 mm ahead of the module row (it sat inside modules 1–4);
- seats: inner sill rails 30 mm further outboard;
- air distribution unit: bottom raised 15 mm, clear of the tunnel top rail.

After the fixes (1.2×: 269 kg tube, 13,248 N·m/°; 1.5×: 341 kg, 21,725 N·m/°; all crash cases hold;
all 16 modules still lift out):

- **Open, needs a decision:** the pedal box (est. 160 mm deep) reaches ~110 mm forward through the
  footwell bulkhead into the front box around the ND subframe's rear mounts (F); 14 driver-side
  bulkhead and front-box tubes run through it.
- Intended: the dash beam tubes inside the dash bracket part; refrigerant lines through the
  bulkhead.
- Contact level (1–4 cm3, ~1 mm): tunnel wall diagonal vs module 4, rn_lo cross member vs the drive
  unit's rear face, fd_hi–cowl_hi vs the front tyre top, tunnel top rail vs the windscreen. The
  front-tyre one ignores steering lock; check it with the swept tyre.
- Floor tubes under the modules must stay ≤ ~28 mm diameter (module bottoms are 15 mm above the
  floor rail centre); at both sizings they do.

## Frame v5: single seat, layout B-V2 (D22), 2026-12-11

`single_frame.py` (run with `~/.venvs/cadquery/bin/python`) builds a mild-steel space frame around
B-V2 from `out/single-layouts.json`: Volt gen 2 pack behind the driver, Tesla small drive unit, HV
box in the nose, MX-5 ND subframes at their mount points (front C, E, F and damper top D from the
front axle; rear J, K, N and damper top L from the rear axle, `road_frame.py` data), legs at 20°
over the ND front crossmember. FSAE rules are the reference; rule minimum sizes are the floor (main
and front hoops and the shoulder bar 25.4 × 2.41 mm, the rest 25.4 × 1.65 mm, as recalled from the
FSAE rules: check the current rulebook). Output: `out/single-frame.json` (nodes, members with size
and utilisation, packaged parts) for a 3-D viewer.

Structure: front bulkhead (X-braced, 600 × 340 mm opening at x −300) with straight upper and lower
crash rails at y ±300 back to the front hoop (x 600, top z 700); footwell cross ties over the
crossmember and under the legs; side impact structure (upper member z 360, lower member, diagonal);
straight-sided main hoop at x 1,347, ±540 mm wide, top z 1,100, shoulder harness bar z 650; main
hoop braces straight back in the y = ±540 planes, outboard of the Volt block; battery bay with
triangulated side walls, floor ties and X under the block, and an X-braced rear bulkhead behind it;
rear box tying J, K, N, L and the tail. 193 members, 80 nodes.

| Result (est.)                                           | Rule-minimum tubes (running loads) | Bulkhead supports sized for the attenuator load |
| ------------------------------------------------------- | ---------------------------------- | ----------------------------------------------- |
| Tube mass / with 25% for nodes and brackets             | 82 kg / ~103 kg                    | 92 kg / ~115 kg                                 |
| Torsional stiffness (target 1,500–3,000 N·m/°)          | ~2,200 N·m/°                       | ~3,300 N·m/°                                    |
| Peak stress, 3 g bump / 1.2 g brake / 1.2 g corner      | 145 / 134 / 98 MPa                 | 145 / 134 / 98 MPa                              |
| Helmet under the front hoop to main hoop line (rule 50) | 56 mm                              | 56 mm                                           |
| Volt block lifts straight out                           | yes, no tube over its footprint    | yes                                             |

- **Running loads:** every member at its rule minimum carries the four road_frame cases (3 g bump,
  1.2 g braking, 1.2 g cornering, 0.9 + 0.9 g) at the B-V2 masses: peak 145 MPa, 1.24× under the
  welded yield (180 MPa) and 2.1× under the tube's yield (305 MPa). Worst members: the rear floor
  ties into the ND rear mount J and the C–E crossmember rail (0.8 of the welded allowable).
- **Frontal crash (open):** an FSAE-style attenuator test at this car's mass (709 kg, 7 m/s) means
  17.4 kJ, 2.36× a 300 kg car's. At a 20 g mean the crush length is the same ~125 mm, but the mean
  force is ~139 kN. Applied to the bulkhead corners and reacted by the car's inertia, the bulkhead
  and its supports reach 1.0–1.4× the tube yield even at 44.45 × 3.05 mm (the catalogue's largest),
  and the battery-bay floor ties carry up to ~10× (they were not sized for it). The linear model is
  harsh, but the load path is wrong: forces enter high (z 360–700) and the masses sit low (Volt
  block, drive unit), so they turn corners in bending. Needs straight rails from the bulkhead to the
  battery bay and drive-unit mounts, and battery retention sized for the crash pulse. The attenuator
  itself (2.4× the standard part's force) is also open.
- **Clashes:** none against the driver, the Volt block or the drive unit. 26 members that end on the
  ND front mounts C, E, F touch the crossmember envelope by design (the mounts are on its top; the
  envelope is an estimate). The rear subframe is still a placeholder box, so rear clashes aren't
  checked.
- **Not modelled:** frame self-weight in the load cases (as in road_frame), buckling, the
  attenuator, harness mounts, steering column, pedal box, body mounts, the ND rear crossmember and
  the drive unit's real size and mounts.
- **Layout item found:** the HV box in the nose (x −420..−40, y ±250, z 470–600 in
  single_layouts.py) overlaps the driver's feet and sits in the crush zone ahead of the bulkhead.
  The frame model lumps its mass inside the survival cell beside the footwell instead; its real
  position is George's call.

### Frame v5.1: tapered main hoop and the crash load path (2026-12-11)

George, 2026-12-11: fix the frontal crash load path, and "keep the taper over the driver's head from
our previous design".

- **Tapered main hoop:** the legs stay at ±540 mm (the battery bay width) up to the shoulder harness
  bar (z 650), then lean in to a 300 mm wide top (±150, as narrowed on 2026-12-06). At helmet height
  the legs are 107–367 mm outside the 6'2" helmet; the helmet is still 56 mm under the hoop line.
- **Braces:** from 40 mm under the hoop top back to the rear bay bulkhead, 48° off the hoop. They
  now cross over the battery bay, so the pack lifts out only with the braces **unpinned**: they need
  FSAE-style removable braces with double-shear pinned joints (not detailed).
- **Crash load path:**
  - The Volt pack is held by crash-rated retention: it bolts to both bay walls at the floor rail and
    the side impact rail (z 69 and 360), so its forward load goes into straight rails, not floor
    ties.
  - The drive unit's front mounts sit on the rear bay bulkhead (new node `du_f`, z 334), so its load
    goes straight into the bay walls.
  - The bay bulkhead is centred in the 52 mm gap between the pack and the drive unit.
  - Every member is now sized for the 139 kN attenuator load at the tube's yield (305 MPa). The
    catalogue gains 50.8 × 3.05 mm for the front hoop top and its rails. Sizes are mirrored, so the
    frame is symmetric.

| Result (est.)                               | v5             | v5.1                      |
| ------------------------------------------- | -------------- | ------------------------- |
| Tube mass / with 25% for nodes and brackets | 92 kg / 115 kg | 107 kg / 134 kg           |
| Torsional stiffness                         | ~3,300 N·m/°   | ~6,700 N·m/°              |
| Peak stress, 3 g bump / 1.2 g corner        | 145 / 98 MPa   | 97 / 93 MPa               |
| Frontal crash, peak stress (tube yield 305) | ~3,270 MPa     | 292 MPa                   |
| Battery lifts out                           | yes            | yes, with braces unpinned |

- **HV box moved to the rear (George, 2026-12-11; design-spec D22):** the frame is now built on
  layout B-V. The box is 10 mm above the drive unit and behind the rear damper-top cross tube (x
  2,299–2,679, z 534–664), on a tray between the rear upper rails, and the clash check now includes
  it. Split 38/62 with driver. Re-sized: 106 kg of tube (~132 kg), ~6,100 N·m/°, worst driving load
  118 MPa, crash peak 302 MPa vs 305. The v5.1 column above is the run before this move.
- **Radiator in the nose (George, 2026-12-11):** radiator + fan, ~8 kg with the longer hoses and
  coolant (est.), at x −510 to −330, z 640–760: ahead of the bulkhead and above the attenuator,
  whose real size will set the space. The HV box, DC-DC, 12 V and pump (~37 kg) stay at the rear.
  Split 40/60 with driver; 106 kg of tube, ~6,100 N·m/°, worst driving load 114 MPa, crash peak 300
  MPa vs 305.
- **Still open:** the attenuator that makes 139 kN (about 2.4× the standard part; now sized, see the
  crash box section below); a buckling check on the compressed rails, which run near 0.9 of yield in
  the crash case; the brace pin joints and battery brackets. At rule-minimum tubes the v5.1 geometry
  weighs 85 kg of tube (2,300 N·m/°) but reaches ~3.5× yield in the crash case. The crash, not the
  driving loads, sizes this frame. Stiffness is now well over target, so there's room to lighten
  members the crash case doesn't load.

### Crash box and anti-intrusion plate (frame v5.2, 2026-12-11)

George, 2026-12-11: "Let's do the crash box." `crash_box.py` sizes it and writes
`out/crash-box.json`; `single_layouts.py` and `single_frame.py` read that file, so run it first.

- **Target:** the FSAE test speed (7 m/s) at this car's mass with driver (720 kg, rounded up): 17.6
  kJ, 2.4× an FSAE car's energy. Mean deceleration aimed at 12–15 g, under FSAE's 20 g, so the box
  doesn't size the frame.
- **Box:** pre-crushed aluminium honeycomb, Hexcel HexWeb CR III 5/32-5052-2.6 (crush strength 90
  psi = 0.62 MPa typical; data sheet DS 2100). The block is 600 × 250 mm across the face (the full
  bulkhead width, z 380–630 under the radiator) and 280 mm long, about 1.8 kg.
  - Mean force 93 kN, 13.2 g, over a 190 mm stroke (70% of the length, the minimum stroke Plascore
    quotes for crush core).
  - Box nose at x −671, 371 mm ahead of the bulkhead.
- **Frame design load 118 kN:** the mean × 1.15 for crush-strength scatter (Hexcel gives typical
  values only; density is ±10%) × 1.10 for what pre-crushing leaves of the initial peak (est.). The
  frame was sized for 139 kN before, so it got lighter.
- **Anti-intrusion plate:** an aluminium sandwich, 3 mm 6061-T6 skins on a 60 mm 1/8-5052-8.1 core,
  covering the bulkhead (600 × 340 mm), ~5.9 kg.
  - It spans across the car onto the two bulkhead side posts, because the top and bottom cross tubes
    can't take a distributed load in bending.
  - Hand check at 118 kN: skins 187 MPa (yield 276), core shear 3.7 MPa (minimum 4.6).
  - A solid 6061 plate doing the same job would be ~25 mm thick and ~14 kg.
- **Bulkhead side posts:** carry the plate as a 236 N/mm line load, so they are 50.8 × 3.05 mm (228
  MPa in the hand check). In the frame model the box force enters each post at its three nodes by
  tributary share (bottom 21%, middle 62%, top 17%).
- **Radiator** moves forward to clear the plate (x −581 to −401, still above the box).

| Result (est.)                       | v5.1, radiator in the nose | v5.2, crash box sized |
| ----------------------------------- | -------------------------- | --------------------- |
| Car / with driver                   | 609 / 709 kg               | 617 / 717 kg          |
| Front/rear split with driver        | 40/60                      | 41/59                 |
| Frame crash design load             | 139 kN                     | 118 kN                |
| Tube mass / with 25%                | 106 / 132 kg               | 99 / 124 kg           |
| Torsional stiffness                 | ~6,100 N·m/°               | ~4,600 N·m/°          |
| Worst driving load                  | 114 MPa                    | 108 MPa               |
| Frontal crash peak (tube yield 305) | 300 MPa                    | 305 MPa               |

- **Before building:** a press crush test of a pre-crushed sample block, or the supplier's crush
  certificate (Plascore and Hexcel pre-crush and certify to order). Also an FEA or test of the plate
  on the bulkhead, and a buckling check of the compressed rails.
- Box candidates within 12–15 g (narrower and shorter, but they load the plate as a patch):
  3/8-5052-3.0 at 500 mm wide, 1/4-5052-3.4 at 400 mm, 1/8-5052-3.1 at 400 mm.

### Weight and stress pass (frame v5.3, 2026-12-11)

George, 2026-12-11: drop the battery-bay floor X, keep the cockpit floor X, "let's do a full stress
/ weight saving pass", and "target torsional stiffness above 3500".

- **Buckling check added** (`single_frame.py`): each compressed tube is a column between its end
  nodes, effective length factor 0.9 (est.), Johnson below the Euler transition, 305 MPa tube yield.
  Running cases keep the 1.7 margin (305/180); the crash case uses 1.0. Buckling doesn't govern any
  tube: the worst is 0.74 of its limit (front box upper rail). Bending interaction isn't included.
- **Greedy removal pass** (`single_lighten.py`, `out/single-lighten.json`). Each round tries
  removing every non-rule tube, re-sizes the whole frame for every case (stress and buckling), and
  keeps the removal that saves the most mass while torsion stays ≥ 3,500 N·m/°, no new clash
  appears, the pack still lifts out and no node drops below 3 tubes. `single_frame.py` now applies
  the result by default.
- **Kept out of the pass**, because they do jobs the load cases don't model:
  - the FSAE rule tubes (hoops, braces, side impact, bulkhead, shoulder bar, bulkhead crash rails);
  - the rear box, tail and battery-bay rear bulkhead (rear impact on the HV box and pack);
  - the battery bay side walls (side impact on the pack);
  - the seat cross ties and the cockpit floor X.
- **Removed (10 groups):**
  - the main hoop plane X and its z 360 cross tube;
  - the drive unit mount diagonals to the bay bulkhead top and bottom;
  - the battery bay mid floor cross tie;
  - the ND rear J cross tie (the ND rear subframe spans it);
  - two front box diagonals (fu_F–fw2, fu_F–F);
  - the front hoop floor tie;
  - the footwell cross tie at the soles (z 360).

**Battery bay floor diagonal (2026-12-11).** With the floor X dropped and the mid floor cross tie
removed by the pass, nothing crossed under the pack between the main hoop and the bay bulkhead.
George put back one diagonal, corner to corner (mh_lo left to bb_lo right, 1.24 m, 25.4 x 1.65), and
it is kept out of the weight pass. The frame re-sizes to 86.5 kg of tube (+0.5 kg net); torsion is
unchanged at ~4,190 N·m/° and the diagonal runs at 0.36 of its stress limit. The pack tray that
closes the bay is still to be designed.

**Battery bay floor crossmember replaces the diagonal (2026-12-11).** When the tubes went to
pre-cutting, George asked whether the floor should be an X for battery protection and weight. Four
layouts were compared, using the farthest point under the pack from any floor tube as a stand-in for
how far a ground strike can push the tray up into the pack (the tray-to-pack gap is the ~25 mm tube
depth): no floor tube 301 mm; the diagonal 222 mm (+1.1 kg); an X 175 mm (+2.4 kg); a straight
crossmember across mid-bay (bm_lo, the tube the weight pass removed) 160 mm (+1.0 kg). Torsion is
4,194–4,198 N·m/° for all of them. George chose the crossmember: best coverage, the diagonal's
weight, square-ended and welded at empty mid-wall nodes, and its top sits 0.3 mm under the pack's
base as a backstop. It is in `KEEP` in `single_frame.py` and protected in `single_lighten.py`; the X
stays available as `FRAME_VARIANT` `bay_floor_bigx`. Result: 86.5 kg of tube, 4,198 N·m/°, tray
shear 1.2 MPa against 14.4 MPa buckling. A real ground-strike case is still not modelled.

**Battery bay tray (2026-12-11).** George chose 2 mm 5052-H32 sheet, bonded and riveted under the
bay floor tubes (over a honeycomb panel, steel sheet or a bolted cover), 3.5 kg. The pack still
lifts out the top. `single_frame.py` models it as two shear panels (main hoop to mid bay, mid bay to
bay bulkhead), each replaced by a pin-ended X of the same shear stiffness (A = G t L³ / 2 E a b),
and reads the panel shear from the corner displacements. Result (est.): torsion 4,191 → 4,198 N·m/°,
worst panel shear 0.6 MPa against 14.4 MPa elastic shear buckling (edges simply supported). Torsion
goes round the bay's walls and bulkheads, not across its floor, which is also why the diagonal added
nothing. (The diagonal was later replaced by a crossmember; see the paragraph above.) The tray's job
is to close and protect the bay. Not checked: a ground strike or the pack dropping onto the tray.
The tray's underside is ~54 mm above the ground at the estimated ride height.

- **Not modelled after the pass:** the pedal box, steering column and seat mounts. The footwell and
  front hoop floor ties that went may come back as their mounts.

| Result (est.)                        | v5.2          | v5.3          |
| ------------------------------------ | ------------- | ------------- |
| Members                              | 204           | 185           |
| Tube mass / with 25%                 | 99.4 / 124 kg | 86.0 / 108 kg |
| Torsional stiffness (target ≥ 3,500) | ~4,600 N·m/°  | ~4,190 N·m/°  |
| Peak, 3 g bump / 1.2 g corner        | 108 / 100 MPa | 116 / 93 MPa  |
| Frontal crash peak (tube yield 305)  | 305 MPa       | 301 MPa       |
| Worst buckling (fraction of limit)   | not checked   | 0.74          |

The pass stopped because no single further removal kept every tube under its allowable; stiffness
(~4,190) wasn't the limit. Every tube that the pass left at its rule minimum is there for the rules,
not the loads (25 tubes run under a quarter of their allowable). A first run without the rear bay
bulkhead protected took that bulkhead out too (81.8 kg); it's the pack's wall against the drive unit
in a rear hit, which the model doesn't load, so it stays.

## Design checks, 2026-12-11

**Lap energy (`lap_energy.py`).** Point-mass lap simulation (power- and traction-limited
acceleration, braking at the grip limit, corners at the grip limit) on a representative 4.95 km
course with Thunderhill East's length; the corner list is made up, not Thunderhill's geometry.
Inputs (est.): 717 kg with driver, CdA 0.60, Crr 0.012, μ 1.10, 40/60, 120 kW pack cap, 88% drive
efficiency, 40 kW regen at 80%. Result: 2:30 lap, 119 km/h average, 206 km/h top, **2.62 kWh a lap
net of regen, 63 kW average**. The Volt pack's 14 kWh usable (GM's window) to 16 kWh (a wider one,
est.) lasts **13–15 min at full pace**, against George's 30-minute session. Power caps: 100 kW 15–17
min (+3.6 s a lap), 80 kW 18–20 (+8.5 s), 60 kW 22–25 (+15.5 s), 50 kW 25–29 (+20 s), 40 kW 30–35
(+26.5 s). Heat at full pace: ~5.7 kW in the pack (251 A rms through an estimated 90 mΩ) and ~8.1 kW
in the drive unit and inverter, which sizes the radiator. The pack resistance is a guess with no
datasheet read; the lap figures are good to perhaps ±20%.

**Ground strike on the bay tray (`tray_strike.py`).** Hand check of a point strike at the farthest
point from a tube (160 mm), as a circular plate: plastic collapse at 2πMp–4πMp, which doesn't depend
on the span. The 2 mm 5052 tray dents at **1.2–2.4 kN (17–34% of the car's weight)** and deflects
~24–30 mm at that load, about the 25 mm gap to the pack's base. So the 2 mm tray is a debris and
closure panel, not a skid plate: a hard strike between tubes can dent it into the pack. 3 mm dents
at 2.7–5.5 kN (5.3 kg), 4 mm at 4.9–9.7 kN (7.0 kg), 5 mm at 7.6–15.2 kN (8.8 kg). **George,
2026-12-12: 4 mm tray** (7.0 kg, +3.5 kg). The frame re-sizes to 87.5 kg of tube, 4,273 N·m/° (the
thicker tray adds a little shear stiffness), tray shear 0.6 MPa against 57.5 MPa buckling, tray
underside ~52 mm above the ground.
