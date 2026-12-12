# 07-011 build plan: what remains (single-seat racer, D22)

Written 2026-12-11, after frame v5.3, the crash box and the battery bay tray. It replaces the
road-car build phases in [design-spec.md](design-spec.md) §10 for the D22 car. Every mass and size
here is an estimate unless it says otherwise.

George, 2026-12-11: "Let's also plan out what remain on the build, I would like to add lights and
blinkers and mirrors to the car". Asked what they're for, he chose **track now, street later**: fit
DOT-marked lamps, blinkers and mirrors now so they won't need replacing if the car is registered
later, but don't plan the rest of registration (R11 stays dropped).

## Where the design stands

| Area                | State                                                                                                                                                   |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Layout              | B-V: Volt gen 2 pack behind the driver, Tesla small drive unit at the rear, HV box over it, radiator in the nose. ~620 kg car (est.), 40/60 with driver |
| Frame               | v5.3 beam model: ~108 kg plus a 3.5 kg bay tray, ~4,200 N·m/°, every load case and the frontal crash pass (linear)                                      |
| Crash structure     | Honeycomb crash box and sandwich anti-intrusion plate sized on paper                                                                                    |
| Suspension, brakes  | MX-5 ND subframes, uprights, hubs and brakes, 17" wheels (D15)                                                                                          |
| Battery             | Volt gen 2 pack, re-boxed, GM's own BMS (BECM)                                                                                                          |
| Not designed at all | Body, cockpit controls, seat and harness mounts, HV box contents, cooling loops, LV system, lights and mirrors                                          |

## Remaining design work

In rough order: each block needs the ones above it. Decisions are asked one at a time.

### 1. Decisions still open from D22

- ~~Run time~~ **decided (George, 2026-12-11): one 30-minute track session at full pace** between
  charges (autocross is then easy). The pack is fixed, so this sizes cooling and pack use. Rough
  estimate: the Volt pack (18.4 kWh nominal) gives ~20–30 min at track pace, so 30 min may be at its
  limit. **Next:** an energy check (lap simulation of Thunderhill at the car's power and mass)
  before the cooling is sized; if it falls short, cap power or accept shorter sessions.
- ~~Space~~ **decided (George, 2026-12-11): George welds the frame himself, in his garage**, which
  fits a small welding table. He first chose to outsource it, then changed after seeing the cost (a
  shop-built one-off frame is roughly $10,000–20,000, estimated from listed prices; see the
  2026-12-11 session). He expects to need MIG practice and fixtures to hold the frame square: see
  [Frame fabrication](#frame-fabrication-george-welds-it) below.
- **Venues** (George, 2026-12-06): autocross (SCCA SF Region, Crows Landing) first, private track
  days (Thunderhill formula group) second; see [venues.md](venues.md).
- ~~Transport~~ **decided (George, 2026-12-11): rent a car trailer (and a tow vehicle if needed) per
  event.** No trailer to store; tie-down points on the frame and a winch or push-on plan are needed,
  and the car must roll and steer without HV power.
- **Budget** (R10): the $42,000 cap was set for the road car.

### 2. Source and measure the big donor parts

The frame is built around estimated shapes. Before it is frozen:

- Buy the **Tesla small drive unit** and measure its mounts and envelope (the model uses a box).
- Buy the **Volt gen 2 pack**: check its health, find out whether its sections can be separated and
  re-boxed, and measure them (the model uses one 520 × 1,000 × 460 mm block).
- Buy or measure the **ND subframes**: the rear crossmember and the front crossmember height are
  estimates, and the footwell ties clear the front one by only millimetres.
- Choose how the **drive unit is controlled** (the Tesla inverter needs a third-party control board)
  and confirm it can cap power near the pack's ~120 kW.

### 3. Finish the frame

- Pedal box, steering column, seat and harness mounts. Some tubes the weight pass removed may come
  back as their mounts.
- Lamp and mirror mounting tabs (section 8).
- Pinned joints for the removable main hoop braces (double shear).
- Rear and side impact cases, a ground strike on the bay tray, and the pack-retention brackets.
- Check the FSAE tube sizes against the current rulebook (the model uses sizes from memory).
- Crash box: a press crush test of a pre-crushed sample or a supplier certificate, and an FEA or
  test of the plate on the bulkhead.
- Freeze the frame, export it to Onshape, and order laser-cut, notched tube and bent hoops.
- Export the fixture drawings (build board, node fixtures, pickup fixtures) from the same CAD.

### Frame fabrication (George welds it)

This is the spec's §4 fabrication plan, now with George welding all of it. Costs are rough
estimates.

**Material and cutting.** Mild steel (DOM/ERW) at FSAE sizes, as the beam model already assumes (305
MPa tube yield, 180 MPa welded). Mild steel is what MIG suits; don't switch to 4130. Every tube is
laser-cut and notched from the CAD by a tube-laser service, so fit-up doesn't depend on hand
notching. The main and front hoops are ordered bent from a bending service rather than buying a
bender. Est. $2,000–4,000 for tube, cutting and bends.

**MIG practice before the frame** (proposed):

1. A beginner MIG class at a community college or makerspace (cost and schedule to check).
2. Practice on the frame's own tube sizes and walls, ordered with the frame tube: butt joints,
   fish-mouth T joints at 90° and at shallow angles, cluster nodes with three or four tubes, and
   vertical and overhead positions, because the frame can't always be turned.
3. Test the practice welds: saw through them and etch the cut face to check penetration, and break T
   joints in a vise to see whether the weld or the tube fails. Move to the frame only when a run of
   coupons of each joint type passes.
4. Build the welding table and the frame jig as the first real projects: they are practice that gets
   used.

**Fixtures to keep the frame square:**

- **Small welding table** in the garage for flat sub-assemblies: bulkheads, hoop bracing, tabs and
  brackets.
- **Frame build board**: a flat, level base about the frame's length (~3 m) and width, for example a
  ladder of rectangular steel tube on levelling feet, shimmed flat to about 1 mm. It has a
  centreline and reference holes marked from the CAD datums. It must fit the garage with room to
  work around it (length to check).
- **Node fixtures**: laser-cut steel plates or uprights, exported from the CAD, that bolt to the
  board at known positions and cradle each tube or node at its height. Hoop and bulkhead templates
  hold those in plane.
- **Pickup fixtures**: bolts through the suspension pickup holes locate the mounting tabs, so the
  geometry comes from the jig, not from measuring.
- **Welding sequence**: tack the whole frame in the jig first, check the diagonals and the pickups
  against the CAD, then weld in short balanced stitches, alternating sides and letting it cool, with
  the frame clamped in the jig until all the welding is done. Measure again after release.

**Tools** (George already owns a helmet, gloves and jacket): MIG welder and gas (~$1,400, spec §12),
angle grinder and flap discs, plenty of clamps and welding magnets, a square, level, tape and a
cross-line laser, a fire extinguisher and ventilation. The welder likely needs a 240 V outlet in the
garage (to check). Build board and fixtures est. $500–1,500.

**Est. total for a self-built frame:** about $4,000–7,000 including tools, against ~$10,000–20,000
for a shop-built one. This does not include George's time, which is the real cost.

### 4. Cockpit

Seat, 5- or 6-point harness, head restraint, quick-release wheel, steering rack and column (ND rack
or a quick rack), pedals and master cylinders, brake bias, and the dash. Brake boost: the ND booster
needs vacuum, which an EV doesn't make; choose an electric vacuum pump or no booster.

### 5. High voltage

HV box layout (contactors, precharge, fuses, DC-DC), insulation monitor, shutdown circuit and
buttons, inertia switch, BSPD, accelerator sensors, HV-live light, HV cable runs, charger and
charging inlet, and decoding the BECM's CAN messages. All of it is a hard gate before first HV
power-up (R6).

### 6. Cooling

Loops for the pack, the drive unit and inverter, and the DC-DC; pump, radiator and fan in the nose,
hose runs past the driver, and fill and bleed points.

### 7. Low voltage, control and data

12 V battery and DC-DC charging, fuse and relay box (or a power distribution module), VCU, CAN bus
and DBC, logger, dash, wiring harness. The lights in section 8 hang off this system.

### 8. Lights, blinkers and mirrors (new, 2026-12-11)

**Rule: buy only DOT-marked lamps** (FMVSS 108) and mirrors that meet the California Vehicle Code,
so a later registration doesn't mean replacing them. The lists below are from memory and must be
checked against FMVSS 108 and the CVC before parts are bought.

**Lamps (passenger-car set, to verify):**

| Function                                  | Count                          | Note                                                                                                                |
| ----------------------------------------- | ------------------------------ | ------------------------------------------------------------------------------------------------------------------- |
| Headlamps, high and low beam              | 2                              | Universal DOT LED units (e.g. 5¾" or 7" round in buckets); mounting height has a legal band (≈ 22–54 in, to verify) |
| Front turn signals and parking lamp       | 2, amber                       | Often combined with the front side marker                                                                           |
| Tail lamps                                | 2, red                         |                                                                                                                     |
| Stop lamps                                | 2 + a centre high-mounted stop | FSAE already needs a brake light; the centre one can be that light                                                  |
| Rear turn signals                         | 2, red or amber                | Hazard function flashes all four                                                                                    |
| Side markers and reflectors               | front amber, rear red          |                                                                                                                     |
| Rear reflectors, plate lamp, reverse lamp | as required                    | Plate lamp and reverse lamp only matter for the street                                                              |

**Where they go (from the frame model):**

- **Front:** the nose holds the crash box (z 380–630) and the radiator above it (z 640–760), so the
  headlamps go outboard of the crash box, beside the nose or on the front suspension box, where they
  don't stiffen the crash path. The nose sits low, so the headlamp height band is the first thing to
  check.
- **Rear:** on the tail and rear box (tail rail z 200–560), clear of the drive unit and the HV box.
- **Mirrors:** one each side, on the cockpit edge rail or the front hoop, mounted stiffly enough not
  to shake at speed. The CVC needs a left outside mirror plus one more (to verify); an open car has
  no inside mirror, so that means both sides.

**Electrics:** about 12 V LED loads, a few amps in all. A dash switch panel for blinkers, hazards
and headlamps, the VCU or power module as the flasher, the brake-light switch shared with the brake
pressure sensor that feeds the BSPD, and a headlamp relay. Wiring comes with the LV harness (section
7).

**Mass (est.):** ~4–6 kg for the lamps, mirrors, brackets and wiring.

**Decisions (all three closed 2026-12-11):**

1. ~~Lamp source~~ **decided (George, 2026-12-11): universal DOT LED lamps** (kit-car or motorcycle
   units) on frame brackets, not donor lamps. They don't wait on the body and are easy to keep in
   the headlamp height band. Buy known brands and check each lamp is marked for its function: fake
   DOT marks are common.
2. ~~Mirror type~~ **decided (George, 2026-12-11): race-style mirrors on stalks**, one each side,
   clamped stiffly near the front hoop. Choose glass big enough to give the rear view the CVC
   requires (distance to verify), mounted where the rear tyres don't block it.
3. ~~Switchgear~~ **decided (George, 2026-12-11): a dash switch panel** (blinker, hazard, headlamp,
   high beam). The VCU or power module flashes the lamps and times blinkers out, so nothing crosses
   the quick-release wheel. Wheel buttons could be added later.

### 9. Body

No bodywork has been designed. The lamps, mirrors, radiator ducting and crash box need a nose, side
pods and a rear deck to sit in or behind. Material (fibreglass, aluminium panels or composite
sandwich) and how much of the car it covers are open.

## Build phases

| Phase | Work                                                                                             | Exit                                                          |
| ----- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------- |
| 0     | Close the D22 decisions (run time, venues and transport, budget, assembly space)                 | Decisions recorded; budget v3                                 |
| 1     | Buy and measure the drive unit, pack and ND subframes; choose the drive unit control             | Real dimensions in the model; pack health known               |
| 2     | Finish the frame, cockpit, lamp and mirror mounts in CAD; crash box test; MIG class and practice | Frame frozen; tube ordered; crush test passed                 |
| 3     | Bench powertrain: drive unit, VCU and logging at low voltage, then HV, with the BECM decoded     | Motor spins under VCU control; every §8 fault tested          |
| 4     | Build the jig; weld the frame; suspension, steering, brakes; rolling chassis                     | Rolling chassis, alignment set                                |
| 5     | Pack re-box and test                                                                             | Pack passes isolation, BMS and charge tests                   |
| 6     | HV box, cooling, LV harness, lights and mirrors; first low-speed runs in a lot                   | Brake lock test; every shutdown path verified; all lamps work |
| 7     | Body, shakedown, data-driven setup, first autocross or track day                                 | Completes an event session                                    |

## Later, if the car is registered

Not planned (George, 2026-12-11). The road items that were dropped with R11 would come back:
windshield, fenders, bumpers, horn, speedometer, parking brake, DOT road tyres, plate mount, and the
California specially-constructed-vehicle inspection. Fitting DOT lamps and legal mirrors now keeps
that door open.
