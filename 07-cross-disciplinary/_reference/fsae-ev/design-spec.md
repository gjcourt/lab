# Scratch-built electric FSAE-style car: design spec (draft 0)

Status: **draft 0, 2026-12-05.** Starting point for discussion. Every number marked _(target)_ is an
initial target taken from typical FSAE EV practice, not a calculation, and every rule reference must
be checked against the current FSAE rulebook before it drives a design choice. Decisions that are
George's are listed in [Open decisions](#open-decisions) and are not assumed anywhere else.

Companion: [used-car price survey](used-car-price-survey.md) (buy vs build).

## 1. Purpose and scope

**Revised 2026-12-11 (George): back to a single-seat racer**, FSAE-inspired, keeping the Tesla drive
unit and the ~400 V pack. In George's words: "I'd like to pick the car project back up, but go back
to the single seat racer inspired by fsae but using the Tesla motor. I'd like to keep the 400v
voltage, but essentially drop all the road car requirements." The road-car requirements (R2 range,
R11–R17) and decisions tied only to road use (D11–D13, D18–D21) are dropped; see D22. The road-car
text below is kept as history until each section is rewritten.

**Revised 2026-12-06 (George):** a **two-seat electric road car** with real suspension
(unequal-length double wishbones) and a steel space frame, registered in California as a specially
constructed vehicle, for **commuting and school runs**; autocross is secondary. In George's words:
"I guess the more realistic usage for me is in public roads vs as a pure race car", "I think I would
prefer a road car with centered batteries", "I could drive my kid to school and potentially to
work", and "Realistically that's the most practical option - everything else holds - ease of
maintenance and repair."

Drafts 0–3 (and [proto-chassis/](proto-chassis/)) describe a single-seat, open-wheel track car.
Their methods carry over (kinematics, frame FEA, packaging, Onshape export); the geometry gets
reworked for two seats, a centred battery and road equipment.

**In scope:** chassis, suspension, steering, brakes, electric powertrain, accumulator (battery),
vehicle control and data logging, safety systems, a build plan, and verification.

**Out of scope for v1:** aerodynamic downforce (wings, ground-effect floor), carbon monocoque,
torque vectoring / multi-motor, driverless, competing in an FSAE event, and certified crash testing
(federal crash standards bind manufacturers, not a car built for the builder's own use).

### Design philosophy

**Priorities (George, 2026-12-06): maintainability, safety, performance and efficiency.** Every
choice below is judged on those four.

1. **The California Vehicle Code and the specially-constructed-vehicle inspection are binding; the
   FSAE EV rulebook is the reference** (adopted by George, 2026-12-06; D4) for roll structure,
   brakes and high-voltage (HV) safety, where nothing written for road cars applies to a homebuilt
   EV. Road crashes need more than FSAE asks for (R15). Deviate only deliberately, and write down
   why.
2. **Buy the hard-to-validate parts, build the rest.** Motor, inverter, BMS, insulation monitor,
   differential and rod ends are bought. Frame, suspension, uprights, accumulator enclosure, wiring
   and control software are built.
3. **Simple first, fast later.** Steel space frame, one OEM drive unit, OEM (Mazda MX-5 ND)
   suspension, no aero devices. Each can be upgraded once the car runs.
4. **Every safety-critical part gets a calculation or a test before the car moves.**
5. **Economy, availability and maintainability pick the parts** (George, 2026-12-05). Prefer parts
   that are sold by several vendors, in stock in the US, standard in size, and replaceable from a
   catalog in days. Avoid FSAE-only and single-source parts unless nothing common fits. Peak
   performance and minimum mass come second.

## 2. Top-level requirements

| ID  | Requirement                                                                                                                                                                                                                                    | Target / note                                                                                                                                                                                                                                                                                                |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| R1  | Fits occupants 5'7"–6'2" (1702–1880 mm), up to 220 lb, in both seats, with ≥ 50 mm from each head to the rollover hoop line (George, 2026-12-05; road version adopted 2026-12-06)                                                              | Adjustable pedal box; draft 3: head top ~1,226 mm, hoop ~1,286 mm (D6)                                                                                                                                                                                                                                       |
| R2  | **Range: 200 miles is the floor, 300 if possible** (George, 2026-12-06: "Roadster floor range of 200m, 300m if possible"; read as miles). Replaces the track-era 30-min run time                                                               | _(estimate)_ ~32–58 kWh for 200 mi (mixed to 70 mph freeway), ~48–90 kWh for 300 mi; see D14                                                                                                                                                                                                                 |
| R3  | Wheelbase sized by packaging (adopted 2026-12-06)                                                                                                                                                                                              | **~2.8 m** (draft 3: 2,808 mm); Mazda MX-5 ND track 1,495 / 1,505 mm (D15)                                                                                                                                                                                                                                   |
| R4  | Vehicle mass without occupants (adopted 2026-12-06)                                                                                                                                                                                            | _(target)_ ~750 kg; draft 3 estimate ~730 kg                                                                                                                                                                                                                                                                 |
| R5  | Four-wheel hydraulic brakes, two independent circuits, able to lock all four wheels                                                                                                                                                            | FSAE brake test                                                                                                                                                                                                                                                                                              |
| R6  | Every HV safety function in §8 implemented and tested before first power-up                                                                                                                                                                    | Hard gate                                                                                                                                                                                                                                                                                                    |
| R7  | Logs all vehicle signals to onboard storage and streams a live subset                                                                                                                                                                          | George's strength; see §9                                                                                                                                                                                                                                                                                    |
| R8  | ~~Transportable on a small trailer~~: dropped 2026-12-06, road car                                                                                                                                                                             |                                                                                                                                                                                                                                                                                                              |
| R10 | Total build budget **up to $42,000** (George, 2026-12-06; raised from $10,000, then $20,000)                                                                                                                                                   | §12                                                                                                                                                                                                                                                                                                          |
| R9  | Maintainable at home: no exotic tooling for routine work                                                                                                                                                                                       |                                                                                                                                                                                                                                                                                                              |
| R11 | Registrable in California as a specially constructed vehicle (George, 2026-12-06)                                                                                                                                                              | Windshield, bumpers, fenders, lights, horn, mirrors, parking brake, speedometer, belts, DOT road tires (venues.md)                                                                                                                                                                                           |
| R12 | Two adult-size seats (George, 2026-12-06): "The two seats should be for adults, when my kid is old enough they would be in a booster"                                                                                                          | 3-point lap/shoulder belt at each seat, anchor geometry suitable for a booster seat; no car-seat anchors needed                                                                                                                                                                                              |
| R13 | Battery on the centreline, not in the side pods (George, 2026-12-06)                                                                                                                                                                           | D12                                                                                                                                                                                                                                                                                                          |
| R14 | Ground clearance for public roads                                                                                                                                                                                                              | _(proposed)_ ≥ 100 mm loaded, nothing below the wheel rims                                                                                                                                                                                                                                                   |
| R15 | Crash protection for road traffic beyond FSAE: front and rear crush structure, side structure for car-to-car impacts                                                                                                                           | _(proposed)_ no test standard applies; set by calculation (principle 4)                                                                                                                                                                                                                                      |
| R16 | Body no wider than a 2025 Lexus NX (~1,865 mm) so the car fits George's garage (George, 2026-12-06: "I don't want the car to be wider than the nx otherwise it won't fit in my garage")                                                        | Measure the garage and the NX's mirror-to-mirror width; folding mirrors if needed                                                                                                                                                                                                                            |
| R17 | Heating, A/C and air bags, using donor parts rather than custom ones (George, 2026-12-07: "I would like to have room for things like HVAC, air bags, and be able to use donor versions of these so we don't have to custom design/build them") | Layout reserves space for the MX-5 ND HVAC unit, blower, air distribution unit, driver/passenger/seat-side air bags, SAS control module and sensors, plus a high-voltage electric compressor and coolant heater; the frame carries a cross-car dash beam. Air bag deployment timing is unvalidated (see D21) |

R1, R3, R4 and R8 were rewritten for the road car on 2026-12-06 (George adopted the proposals).

## 3. Vehicle architecture

```text
            ┌──────────── steel tube space frame (main hoop, front hoop, side impact) ───────────┐
 front:     │ impact attenuator → pedal box → driver cell → firewall → accumulator → rear frame  │
            └─────────────────────────────────────────────────────────────────────────────────────┘
 suspension:  unequal-length double wishbone ×4, pushrod → bellcrank → coilover, ARBs optional
 powertrain:  accumulator ──HV──> inverter ──3φ──> motor ──chain──> limited-slip diff ──> rear halfshafts
 low voltage: 12 V LV battery → shutdown circuit → AIRs (HV contactors) ; VCU + BMS + IMD on CAN
```

Single rear motor with a chain to a limited-slip differential is the most common FSAE EV layout. It
is simple, cheap and has the most prior art to learn from.

## 3.1 Component selection criteria (principle 5)

Each bought part is scored on: price; **availability** (several vendors, US stock, not
discontinued); **maintainability** (standard fasteners, bolt-on, rebuildable or swappable, service
data published); support community (other builders using it); and only then mass and peak output.

Candidate families to evaluate in Phase 0 (none chosen yet):

| Subsystem          | Lean (economy / availability / maintenance)                                                                    | Instead of                                         |
| ------------------ | -------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| Motor + controller | EV-conversion-market parts with paired, supported controllers (e.g. HyPer 9 or Motenergy-class motors)         | FSAE-specific axial-flux motors and race inverters |
| Battery            | Bolt-together modules or large prismatic cells (used OEM EV modules, or new LFP prismatic) with bolted busbars | Hundreds of spot-welded cylindrical cells          |
| Uprights, hubs     | Production-car donor parts (as Locost / Seven-style builders do), or machined uprights on standard bearings    | FSAE-only hub kits                                 |
| Brakes             | Widely sold hobby-racing calipers and master cylinders with off-the-shelf pads                                 | Bespoke lightweight FSAE brakes                    |
| Dampers            | Common circle-track / club-racing coilovers with standard spring sizes                                         | FSAE-specific high-end dampers                     |
| Wheels, tires      | Sizes with several tire makers and a used market (13", D3)                                                     | A size only one tire maker serves                  |
| Differential       | A common LSD with a rebuild service and parts supply                                                           | A single-source FSAE diff, unless nothing fits     |
| Electronics        | Mainstream MCU, CAN parts, connectors with multiple suppliers (JLC/LCSC stock)                                 | Single-source modules                              |

Trade-offs this accepts: more mass (bigger brakes and modules, donor uprights), lower peak power
density, and lower pack-level energy density (§7.1's mass column becomes an optimistic bound). The
longer wheelbase and raised budget absorb some of it. Voltage (D1) follows from the motor and
controller chosen here: the conversion market clusters around roughly 100–150 V systems, OEM modules
around higher-voltage packs.

Packaging prototype (battery layouts, mass, weight distribution):
[proto-chassis/](proto-chassis/README.md).

## 4. Chassis

- **Type:** steel tube space frame. Material and minimum tube sizes per FSAE rules (4130 chromoly or
  mild steel at the rule-specified sizes).
- **Structure:** main hoop, front hoop and bracing, front bulkhead with impact attenuator, side
  impact structure, firewall between driver and accumulator.
- **Design method:** CAD the frame as a node/tube model, run a torsional-stiffness FEA (target
  _(target)_ 1500–3000 N·m/deg, typical for FSAE steel frames), and check that suspension pickup
  points land on nodes.
- **Fabrication (George is not an experienced welder, 2026-12-05):** the plan avoids depending on
  expert welding:
  - **Mild steel (DOM/ERW) at the rule-allowed sizes rather than 4130.** It is cheaper, more
    forgiving and can be MIG welded, which is far quicker to learn than TIG.
  - **Tubes laser-cut and notched by a tube-laser service** from the CAD, so fit-up is accurate
    without hand notching skill.
  - **George builds the fixture, fits and tacks the frame; a professional welder finishes or
    inspects the roll structure** (main hoop, front hoop, bracing, harness mounts). George welds the
    non-structural parts himself after practice.
  - **Training first:** a welding class at a community college or makerspace before Phase 4, with
    cut-and-inspect practice coupons.
  - Fallback: outsource the whole frame to a chassis shop (costly), or buy a used FSAE frame (D8).
- **Impact attenuator:** buy a standard FSAE attenuator design or use a rules-approved standard part
  rather than designing and crash-testing one.

## 5. Suspension and steering

- **Type:** unequal-length double wishbone, pushrod-actuated bellcranks to coilovers, all four
  corners. Pullrod at the rear is an option for packaging; decide in CAD.
- **Wheels and tires:** 13" (D3, decided 2026-12-05). More brake packaging room and tire choice than
  10"; 10" would save mass and suit tight autocross.
- **Geometry targets** _(starting points, to be set in a kinematics tool)_: roll center slightly
  above ground at front and rear, static camber about −1° to −2°, camber gain to keep the tire flat
  in roll, minimal bump steer, Ackermann somewhere between parallel and full.
- **First-pass kinematics (2026-12-06):** hard points, camber, roll centres, bump steer, Ackermann,
  spring rates and link loads in [proto-chassis/README.md](proto-chassis/README.md) (Suspension);
  every target above is met on paper. The upright geometry is a target the bought or outsourced
  upright has to match.
- **Kinematics tool:** a 3D kinematic model (e.g. OptimumKinematics, Lotus SHARK, or a Python model
  written from scratch, which also teaches the geometry).
- **Parts:** 4130 tube A-arms with rod ends and spherical bearings; uprights machined from aluminum
  (outsourced CNC, e.g. JLC); wheel hubs and bearings either bought (common FSAE suppliers) or
  machined.
- **Dampers:** buy coilovers sized for FSAE (several suppliers make them).
- **Steering:** bought quick-ratio rack, quick-release wheel, steering column with U-joints.

## 6. Brakes

- Four discs, dual master cylinders with a balance bar, two independent hydraulic circuits.
- Front/rear bias set by calculation from the weight transfer under braking, then tuned.
- Brake light and the brake pressure sensors feed the BSPD (§8) and the logger.
- **Regenerative braking** from the inverter is a later add, never a substitute for the hydraulics.

## 7. Powertrain and accumulator

- **Motor:** axial-flux PMSM in the 30–80 kW class is typical (e.g. EMRAX 208/228 class) with a
  matching inverter (e.g. Cascadia Motion class). Exact choice is Open decision D2.
- **Power limit:** FSAE caps accumulator output at 80 kW. Treat that as the design ceiling.
- **Drive:** chain from motor to a limited-slip differential made for FSAE (e.g. Drexler FS class),
  tripod or CV halfshafts.
- **Accumulator voltage:** the big safety choice (Open decision D1). Higher voltage (300–600 V)
  means lower current and lighter cabling, but anything over 60 V DC is lethal-class HV and needs
  the full §8 safety system regardless.
- **Energy:** sized from R2 (see §7.1). Pouch or cylindrical lithium cells in segments, each segment
  within the FSAE per-segment voltage and energy limits so the pack can be handled safely during
  assembly.

Motor/controller options and recommendation: [motor-options.md](motor-options.md) (2026-12-05).
Other component write-ups (2026-12-05/06): [venues.md](venues.md),
[aero-options.md](aero-options.md), [drivetrain-options.md](drivetrain-options.md),
[uprights-options.md](uprights-options.md), [chassis-parts-options.md](chassis-parts-options.md),
[hv-systems-options.md](hv-systems-options.md). Battery options and recommendation:
[battery-options.md](battery-options.md) (2026-12-05).

### 7.1 How much battery is 30–60 minutes? _(estimates, to be replaced with logged data)_

| Assumption                                            | Value (estimate)                                        |
| ----------------------------------------------------- | ------------------------------------------------------- |
| Average power while lapping at pace                   | ~15 kW (FSAE endurance teams use ~5–7 kWh over ~25 min) |
| Usable share of pack (no 0–100% cycling, cold, aging) | ~80%                                                    |
| Pack-level energy density (cells + structure)         | ~150–180 Wh/kg                                          |

| Run time | Energy used | Pack size | Pack mass   |
| -------- | ----------- | --------- | ----------- |
| 20 min   | ~5 kWh      | ~6–7 kWh  | ~35–45 kg   |
| 30 min   | ~7.5 kWh    | ~9–10 kWh | ~55–65 kg   |
| 60 min   | ~15 kWh     | ~19 kWh   | ~105–125 kg |

- **30 min is realistic.** It is a bigger pack than most FSAE cars carry, but the longer wheelbase
  gives it room.
- **60 min is possible but costly.** The pack becomes ~40% of the car's mass, which hurts handling,
  braking and tire wear, and the extra mass itself raises energy use. It also turns cooling into a
  design driver: motor, inverter and cells must shed heat continuously for an hour.
- **Most driving doesn't need 60 min continuous.** Track-day sessions are commonly 20–30 min with
  breaks, and autocross runs are about a minute. Charging between sessions covers a full day.
- Real average power depends on the track, the driver and the power limit set in the VCU, so the
  first track day's logs replace these estimates.

- **Accumulator build:** cell segments, fused, in a fire-retardant enclosure behind the firewall,
  with temperature sensing on a defined share of cells, maintenance plugs between segments, and two
  AIRs (accumulator isolation relays) plus precharge.
- **Charger:** an off-board charger with its own shutdown loop, used outdoors or in a fire-safe
  area.

## 8. HV and driver safety systems

All are FSAE-required in some form and are a **hard gate before first HV power-up** (R6).

| System                                    | Function                                                                                  |
| ----------------------------------------- | ----------------------------------------------------------------------------------------- |
| Shutdown circuit                          | Series loop of switches and fault outputs; opening it drops the AIRs and kills HV         |
| Shutdown buttons + inertia switch         | Driver-reachable and external buttons; an inertia switch opens the loop on impact         |
| IMD (insulation monitoring device)        | Detects HV leaking to chassis; latches a fault (bought, e.g. a Bender unit)               |
| BMS                                       | Cell voltage and temperature limits, opens the loop on a fault (bought, e.g. Orion class) |
| BSPD (brake system plausibility device)   | Hard-wired circuit: hard braking while high current is drawn opens the loop               |
| APPS (accelerator pedal position sensors) | Two independent sensors; disagreement cuts torque                                         |
| Precharge and discharge circuits          | Limits inrush at contactor close; drains the inverter bus at shutdown                     |
| TSAL / ready-to-drive sound               | Light that shows HV is live; audible signal before the car can move                       |
| Driver safety                             | Seat, 5/6-point harness, head restraint, roll hoops, helmet, fire extinguisher at events  |

Latched faults (IMD, BMS) must need a manual reset, so a fault can't clear itself and restart the
car.

## 9. Electronics, control and data

This is the part that plays to George's strengths and that a bought used car would also let him do.

- **VCU (vehicle control unit):** reads APPS and brake pressure, enforces plausibility checks,
  commands torque to the inverter over CAN, handles ready-to-drive state. Off-the-shelf MCU board
  first, custom PCB later (KiCad + JLC, as with the espresso interposer).
- **CAN bus:** inverter, BMS, VCU, dash and logger on one bus with a DBC file kept in the repo.
- **Data logging:** all CAN traffic plus wheel speeds, suspension potentiometers, steering angle,
  IMU and GPS to onboard storage; a telemetry radio streams a subset live.
- **Dash:** small display with state of charge, temperatures, faults and lap time.
- **Software practice:** tests for every plausibility check, and a hardware-in-the-loop bench rig
  (VCU + inverter + motor on a bench) before anything goes in the car.

## 10. Build phases

**For the D22 single-seater, [build-plan.md](build-plan.md) (2026-12-11) replaces this table.**

| Phase | Work                                                                                                  | Exit                                                    |
| ----- | ----------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| 0     | Read the FSAE rulebook and team design reports; decide D1–D7; buy-vs-build decision with price survey | Decisions recorded; budget v1                           |
| 1     | Welding class (MIG); set up workspace and fixture table; find a pro welder for the roll structure     | Passing practice welds (cut and inspected)              |
| 2     | Full CAD: frame, suspension kinematics, packaging with driver model                                   | Kinematics report; frame FEA; design review             |
| 3     | Bench powertrain: motor + inverter + VCU + logging on a test stand at low voltage, then HV            | Motor spins under VCU control; all §8 faults tested     |
| 4     | Frame, suspension and steering fabrication; rolling chassis                                           | Rolling chassis on its wheels, alignment set            |
| 5     | Accumulator build and test                                                                            | Pack passes isolation, BMS and charge tests             |
| 6     | Integration, wiring, shutdown circuit; first low-speed runs in a lot                                  | Brake lock test; all shutdown paths verified in the car |
| 7     | Shakedown, data-driven setup, first autocross / track day                                             | Completes an event session                              |

## 11. Tools and space

Garage space for a ~3 m car plus a fixture table; TIG welder; tube notcher; chop saw; drill press;
basic machining or a CNC service; torque wrenches; HV-rated insulated tools, gloves and meter (CAT
III or better); fire extinguisher suited to lithium batteries; a trailer.

## 12. Budget

**Up to $42,000 total** (George, 2026-12-06; first stated as $10,000, then $20,000). The first-pass
table below was written against $20,000; §12.1 supersedes it. Every figure below is a rough
first-pass estimate to be replaced with real quotes in Phase 0. It exists to show whether the budget
closes, not to price parts.

| Line                                                       | New / mainstream parts _(est.)_ | Salvage-EV route _(est.)_ |
| ---------------------------------------------------------- | ------------------------------- | ------------------------- |
| Motor + controller                                         | $3,000–5,000                    | $500–2,000                |
| Battery (≥ 10 kWh) + BMS                                   | $2,500–4,500                    | $1,500–3,000              |
| HV safety (IMD, contactors, fuses, precharge) + charger    | $1,000–1,500                    | $1,000–1,500              |
| Frame tube + fabrication consumables                       | $500–1,000                      | $500–1,000                |
| Suspension (rod ends, coilovers, uprights/hubs) + steering | $1,500–2,500                    | $1,000–2,000              |
| Brakes                                                     | $600–1,000                      | $400–800                  |
| Wheels + tires                                             | $800–1,500                      | $800–1,500                |
| Diff, chain, sprockets, halfshafts                         | $500–1,500                      | $500–1,500                |
| Seat, harness, safety gear, LV electronics and logging     | $800–1,200                      | $800–1,200                |
| **Total (excluding tools)**                                | **~$12,000–21,000**             | **~$8,000–16,500**        |

**For the D22 single-seat car, budget v3 in [build-plan.md](build-plan.md) replaces this section's
tables** (2026-12-11).

### 12.1 Budget v2: from the component write-ups (2026-12-05)

Built from the option write-ups instead of the first-pass guesses above. Still listing prices, not
quotes. **The recommended picks total well over $20k; only the budget picks close.**

| Line                                             | Recommended pick                             | Price         | Budget pick                     | Price        | Source                                               |
| ------------------------------------------------ | -------------------------------------------- | ------------- | ------------------------------- | ------------ | ---------------------------------------------------- |
| Motor + controller                               | ME1616 + Sevcon Gen4 S6                      | ~$2,500–3,800 | Same                            | ~$2,500      | [motor-options.md](motor-options.md)                 |
| Battery (4 Tesla modules)                        | New-warranty modules                         | ~$5,200       | Reclaimed modules               | ~$2,800      | [battery-options.md](battery-options.md)             |
| BMS, HV safety, charger, DC-DC, cooling          | Orion, Bender, EV200s, 6.6 kW charger        | ~$6,300       | Same parts (6.6 kW charger)     | ~$5,100      | [hv-systems-options.md](hv-systems-options.md)       |
| Hubs, uprights, wheels                           | RCV hubs, Pegasus/outsourced uprights, Braid | ~$6,500       | RCV hubs, quad knuckles, Keizer | ~$4,000      | [uprights-options.md](uprights-options.md)           |
| Tires (4) _(est.)_                               | 20.5×7-13                                    | ~$900         | Same                            | ~$900        | —                                                    |
| Diff, chain, axles                               | Taylor MK4 + RCV/Taylor axles                | ~$4,500       | Spool + RZR axles               | ~$1,000      | [drivetrain-options.md](drivetrain-options.md)       |
| Brakes, dampers, steering, pedals, harness, seat | GP200, Öhlins, Kaz                           | ~$6,900       | PS-1, Öhlins, Kaz               | ~$5,500      | [chassis-parts-options.md](chassis-parts-options.md) |
| Frame tube, rod ends, wishbone tube _(est.)_     |                                              | ~$2,000       |                                 | ~$1,000      | —                                                    |
| LV electronics, dash, logging, wiring _(est.)_   |                                              | ~$1,500       |                                 | ~$800        | —                                                    |
| **Total (excluding tools and contingency)**      |                                              | **~$36,000**  |                                 | **~$23,600** |                                                      |

- **The gap is ~$3,600 even on budget picks, before the 15% contingency.** The biggest levers: used
  Öhlins or used dampers from a retired FSAE car (~$1,500), and buying a used FSAE car as a donor
  for hubs, uprights, rack, brakes and dampers (D8; see the
  [price survey](used-car-price-survey.md): used ICE cars were seen at ~$500–7,000, often less than
  these parts cost new).
- **Decided 2026-12-06: ceiling raised to $42,000** (George). That covers the recommended picks
  (~$36k) plus 15% contingency (~$41k). The budget picks and a donor car (D8) remain ways to come in
  under it.

- **At $20k, the new-mainstream route fits** in the middle of its range. Recommended: it buys a
  supported motor/controller pair with a vendor, documentation and spares, which serves principle 5
  (maintainability) better than reverse-engineered salvage parts.
- **The salvage route stays as the lever** if quotes come in high: swapping in salvage battery
  modules alone saves roughly $1,000–1,500.
- **Hold ~15% contingency** (~$2,500–3,000). First builds always find unplanned parts.
- **Tools are not in the table total.** Budgeted so far:

  | Tool                                                                                  | Estimate   |
  | ------------------------------------------------------------------------------------- | ---------- |
  | MIG setup: ~$1,000 welder (George's price, 2026-12-05) + 75/25 gas bottle, wire, tips | ~$1,400    |
  | Fixture table                                                                         | not costed |
  | HV-rated insulated tools, gloves, CAT III meter                                       | not costed |

  George already owns a welding helmet, gloves and jacket. Laser welding was compared and not chosen
  for the car: it costs ~$3,300–8,500 and is least proven on T and cluster joints.

- **60 min is limited by mass, not money, at $20k.** ~19 kWh is affordable but makes a very heavy
  pack (§7.1). Design for 30 min; keep space for more modules if testing shows the car carries the
  weight well.

## 13. Risks

| Risk                                     | Mitigation                                                                                 |
| ---------------------------------------- | ------------------------------------------------------------------------------------------ |
| HV injury or battery fire                | §8 gate; segment-level assembly; HV training and PPE; outdoor charging                     |
| Structural failure (welds, rod ends)     | Practice welds, inspection, calculation-or-test rule (§1, principle 4), conservative parts |
| Scope and time (multi-year solo project) | Phases with exits; the bench powertrain (Phase 3) is valuable on its own                   |
| Workspace / noise / neighbors            | Confirm space before Phase 1                                                               |
| Nowhere to drive it                      | Confirm a venue that accepts a homebuilt EV in Phase 0                                     |

## Open decisions

George decides these; the spec does not assume an answer.

- **D1. Accumulator voltage:** decided 2026-12-06: ~228 V nominal (~198–252 V), from D14.
- **D2. Motor/controller:** recommended Motenergy ME1616 + Sevcon Gen4 Size 6 (motor-options.md);
  George to confirm. **Reopened 2026-12-06** by D14 (~228 V pack); leading option a used Tesla Model
  3 rear drive unit ([road-car-research.md](road-car-research.md)). **Decided 2026-12-06 (George):
  "let's do model S small drive unit"**: a used Tesla Model S small drive unit (motor, inverter,
  reduction gear and differential in one), controlled by the AEM Electronics SDU board or the
  open-source openinverter board. To confirm before buying: mass and minimum operating voltage (not
  found in the 2026-12-06 search). **Rear drive first** (George, 2026-12-06: "Let's keep rear drive
  first", after asking about four motors like the Evija and how front drive could work). Front drive
  later would mean custom driven front uprights on the ND front subframe (preferred), a dual-motor
  Model S front end, or another donor's driven double-wishbone front; see the 2026-12-06 discussion
  in proto-chassis/README.md. Whether to reserve space for it now is not decided.
- **D3. Wheel size:** 13" (2026-12-05) superseded 2026-12-06: 17" on Mazda ND 4x100 hubs (D15).
- **D4. Rules posture:** decided 2026-12-06: the California Vehicle Code and SPCNS inspection are
  binding; the FSAE EV rules are a reference (principle 1).
- **D5. Venues:** which autocross / track-day organizations, and do they accept a homebuilt EV?
  **George, 2026-12-06: autocross and private tracks are the main options**; Laguna Seca and Sonoma
  open days are out (open-wheel bans, competition licence). See [venues.md](venues.md).
- **D6. Driver fit:** decided 2026-12-05: fit drivers 5'7"–6'2" (1702–1880 mm), up to 220 lb. George
  is 5'7", ~200 lb. The prototype model shows the 6'2" driver clears the hoop line by ~57 mm (FSAE
  ≥ 50) and the range needs ~100 mm of pedal-box adjustment. Still needed: measurements from a tall
  driver (seated height, hip to heel, shoulder width) to replace the stature-derived estimates.
  Measurement sheet: [driver-measurements.md](driver-measurements.md).
- **D7. Workspace, tools, welding:** where is it built, which tools exist, and how much welding is
  outsourced (§4)?
- **D8. Buy vs build:** decided after the price survey. A used car could also be a reference to
  study, or a donor for parts.
- **D9. Run time:** decided: 30 min floor, 60 min nice to have (R2).
- **D10. Budget:** decided 2026-12-06: up to $42,000 (R10), enough for the recommended picks plus
  contingency (§12.1).
- **D11. Use:** decided 2026-12-06: a road car (California specially constructed vehicle), used for
  commuting and school runs; autocross secondary. Two adult-size seats; George's child rides in a
  booster on the passenger seat once old enough (R12). Open: side-by-side or tandem seating, open or
  enclosed cockpit, commute distance and whether it includes freeway.
- **D12. Battery position:** decided 2026-12-06: on the centreline (not side pods). Exact location
  (behind the seats, under the floor, or a central tunnel) depends on the seating layout (D11).
- **D13. Body and seating style:** George, 2026-12-06: "The design of the body should be between an
  Aston Martin and a lotus", and "I'm looking for more upright seating like the evija or vantage".
  Side by side (George, 2026-12-06). **Roadster** (George, 2026-12-06).
- **D14. Pack size, voltage and charging for R2:** **revised 2026-12-06 (George): 16 modules in
  series**, ~85 kWh, ~365 V nominal (~297–403 V), the Model S's own 96s layout, so the Model S drive
  unit, charger, DC-DC and HV accessories run in their design range (George: "I'm leaning towards
  higher voltage because of donor accessories and charging", then "I agree" to recording it as
  decided). Earlier the same day: **"10 packs in series it is"**: 10 Tesla Model S modules in
  series, ~53 kWh, ~228 V nominal (~200–250 V). This is above the ME1616/Sevcon limits, so D2
  (motor/controller) reopens for a ~200–250 V unit. History: ~9–10 Tesla modules (48–53 kWh, ~700 kg
  car, est.) give ~300 mi of mixed driving or ~190 mi at a steady 70 mph. That many modules in
  series exceeds the ME1616/Sevcon voltage limits, so either parallel strings at ~91 V or a higher-
  voltage motor and inverter (D1/D2 reopen). At 6.6 kW AC a ~50 kWh pack charges overnight (~8 h);
  DC fast charging would need a higher-voltage system. Research 2026-12-06:
  [road-car-research.md](road-car-research.md). Public DC chargers need ≥ ~150–200 V; 10 modules in
  series (~228 V) clears them, and a used Tesla Model 3 rear drive unit (motor, inverter, gearbox,
  diff) is the leading higher-voltage option. Insurance for commuting is the open risk to D11.
  George, 2026-12-06: driving is "mostly city and limited freeway". On the mixed-driving estimate
  (~135–140 Wh/mi), 200 mi needs ~32 kWh (6 modules) and 300 mi ~48 kWh (9); 10 modules in series
  (53 kWh, ~228 V) gives ~300+ mi mixed and the voltage public DC chargers need (est.). George, same
  day: "the optional range to healdsburg from S.F. should be possible". That is ~70 mi each way,
  mostly US-101 freeway (distance not checked against a map). A round trip at a steady 65–70 mph is
  ~140 mi at ~250–260 Wh/mi, ~36 kWh: inside the 10-module pack's ~48 kWh usable (~190 mi at 70
  mph), with ~25% left (est.).
- **D15. Suspension:** **decided 2026-12-06 (George)**: Mazda MX-5 ND parts ("use the latest Miata
  geometry to get benefits of OEM availability"; "Multi link vs double wishbone is the same
  benefit"), with ND front and rear subframes bolted in whole, and "Let's accept the narrower
  stance": ND track 1,495 / 1,505 mm, body ~1.82 m wide (ND 1,735 mm). 4x100 hubs, 17" wheels
  (205/45R17 est.), coilovers. The Tesla drive unit replaces the ND differential on the rear
  subframe (custom mounts and halfshafts). Next: ND subframe mounting dimensions.
- **D16. HV and control parts at ~228 V:** adopted 2026-12-06 (George): Orion BMS 2 60-cell;
  Elcon/TC HK-LF-216-28 6.6 kW charger (70–290 V); Brusa BSC546 DC-DC (150–800 V in) if obtainable,
  else a 220–450 V unit with the BMS ending discharge at ~215 V; **AEM SDU board + AEM VCU200**
  (option A) to control the drive unit, contactors and precharge; precharge sized once the
  inverter's capacitance is known; space and wiring for DC fast charging, controller (Foccci) later.
  See [hv-systems-options.md](hv-systems-options.md).
- **D17. Getting the ND dimensions:** adopted 2026-12-06: buy used ND front and rear subframes with
  suspension and measure or 3D-scan them; a one-day Mazda Service Info pass if the body mounting
  points can't be measured. No public ND drawings or scans exist (NB/NC scans only).
- **D18. Body:** adopted 2026-12-06: design the surfaces in Onshape once the frame and suspension
  points are fixed; fibreglass from CNC-milled moulds. Styling references (mood board, side profile)
  can start now and need George's input.
- **D19. Insurance:** deferred by George (2026-12-06: "I'll worry about insurance later"). Open risk
  to D11: homebuilt policies reportedly restrict commuting (road-car-research.md §5).
- **D20. Crash space:** 2026-12-06. First-order budgets (proto-chassis/crash.py): front OK (~800 mm
  crush, ~21 g mean at 56 km/h); rear too short (464 mm bumper to battery with the drive unit in
  between, ~40 g); side thin (~214 mm to the occupant, ~240 mm to the rear stack). The braced tube
  frame has no crash load paths yet (static check: 20–100x yield). **George: lengthen the rear
  overhang ~250–300 mm** ("Length ok"; ~4.7–4.75 m overall). Body width: R16 (no wider than a Lexus
  NX), so 1,860 mm with box sills, a cockpit trim and sill-to-tunnel ties (George: "Let's go with
  that for now"). First crash pass: frame v4 in proto-chassis/README.md. The HV box and charger move
  out of the front crush zone.
- **D21. HVAC and air bags (R17):** 2026-12-07, George: "Fold this in". Donor: the MX-5 ND, packaged
  the way the ND does it (A/C unit under the scuttle ahead of the passenger, blower outboard, air
  distribution unit on the centreline over the tunnel; air bag (SAS) control module behind the seats
  and two crash zone sensors at the bumper corners, per the ND manual's location index; the SAS
  module also carries the DSC stability-control sensors and needs Mazda M-MDS configuration).
  Electric drive swaps the belt compressor for an HV electric compressor and engine heat for an HV
  coolant heater feeding the ND heater core (donor TBD: Tesla or CX-90 PHEV; check the compressor's
  minimum voltage against the 16-module pack's low end). Frame: a cross-car dash beam behind the
  windscreen base with struts to the tunnel walls. **Open risks:** (1) the ND's SAS module is
  calibrated to the ND's crash pulse; ours will differ, and a late deployment can be worse than
  none. Target: match the ND's frontal pulse if NHTSA publishes its test traces; otherwise George
  decides whether to fit unvalidated air bags. (2) The first row of tunnel modules now sits under
  the HVAC unit and dash beam: it slides back along the tunnel after the second row is lifted out,
  rather than lifting straight up. (3) Whether SPCNS registration requires air bags or HVAC: not yet
  checked. Manual pages: `~/src/mazda-nd-manual/INDEX-HVAC-AIRBAGS-SEATS.md` (US air bag system
  saved 2026-12-07); Tesla Model S counterpart for comparison:
  `~/src/tesla-model-s-reference/INDEX-HVAC-AIRBAGS.md` (both local only). (4) George 2026-12-07:
  "Front batteries should be easily accessible": the sliding-row workaround in (2) is rejected.
  George chose option A the same day: the four modules under the scuttle move to the rear stack, so
  every module lifts straight out from above. Tunnel: one row of 4 on edge between the seats; rear
  stack: 12 flat, 2 rows x 3 layers. Wheelbase 2,808 -> 3,120 mm, body ~4.74 -> ~5.05 m (est.).
  Frame: rear-bay top rail raised to z 650 (outboard of the module ends), a mid-bay station between
  the rows, and the bc_hi-rk_hi brace (over the stack) removed. A cross member behind the stack
  (bb_hi) balances the upper rear rail's inward jog: all crash cases hold at 1.2x and 1.5x; after
  the frame-clash fixes 269 / 341 kg of tube. The budget now uses the crash-sized frame mass: car
  ~1,150 kg without occupants, mixed range ~365/348 mi, 70 mph ~276/271 mi (driver / two adults,
  est.). Open: the pedal box reaches through the footwell bulkhead into the front subframe mount
  box. George 2026-12-07 chose ND donor pedals (hanging pedals, master cylinder forward and up, as
  in the ND): next is saving the ND brake pages (SM1664331-334) and framing a bulkhead opening above
  the F mounts; EV brake boost (electric vacuum pump or electric booster) still to choose.

  **Project paused 2026-12-07** (George: "I'm going to pause this car project. I don't have space
  for it"). State recorded here and in `proto-chassis/README.md`. **Resumed 2026-12-11 as a
  single-seat racer (D22).**

- **D22. Single-seat racer at ~400 V:** 2026-12-11, George (quoted in §1). Dropped: California
  registration (R11), range floor (R2), two seats (R12), centreline-battery rule (R13), road ground
  clearance (R14), road crash structure (R15), garage width (R16), HVAC and air bags (R17), and the
  decisions that served them (D11–D13, D18–D21). Kept: the Tesla Model S small drive unit (D2) and
  **16 Tesla Model S modules in series, ~85 kWh, ~365 V nominal (D14)**. Asked how to reach ~400 V
  given that 16 modules weigh ~400 kg (~25 kg each), against a single-seater's ~300–340 kg drafts
  0–3 target, George chose to keep the 16 modules over a used plug-in-hybrid 96s pack, a pack built
  from new cells, or a lower voltage. Consequence (est.): car mass roughly doubles from the drafts
  0–3 figure, so R4, the frame sizing, brakes and suspension loads need redoing. **Suspension
  (2026-12-11, George): keep the MX-5 ND parts (D15)**, ND subframes, uprights, hubs and brakes, 17"
  wheels, ~1.5 m track, over FSAE-style custom arms or custom arms on ND corners; the ND is sized
  for ~1,050 kg. Still to decide, one at a time: where the 16 modules go, run time (R2 returns to
  30/60 min?), venues and transport (R8), and budget (R10).

- **D22 update (2026-12-11): battery switched to a Chevrolet Volt gen 2 pack (George: "Volt that we
  just researched"), layout B (behind the driver; George: "I prefer b").** Volt gen 2: 96s2p LG Chem
  26 Ah cells (52 Ah), ~355 V nominal, 18.4 kWh (14 usable as GM ran it), 183 kg with its case,
  liquid-cooled, ~120 kW pack power (GM, 2015). It replaces the 16 Tesla modules (400 kg). Layout B
  with the pack re-boxed behind the driver (proto-chassis/single_layouts.py, est.): car ~609 kg,
  ~709 kg with driver, 39/61 front/rear, or 46/54 with the HV box and cooling in the nose. **George
  2026-12-11 chose the nose variant (B-V2): "I like the b v2 variant".** Consequences: drive unit
  power capped near the pack's ~120 kW in the controller; **BMS: keep GM's own battery controller
  (BECM) and its cell-monitoring boards (George 2026-12-11, over an Orion BMS 2 or
  GM-first-then-Orion)**; its CAN messages need decoding (the S2000 team did it, code unpublished),
  it expects the pack intact, so re-boxing must keep its sections and harnesses together, and it has
  a known failure history (NHTSA PE23022). D16's Orion BMS 2 is dropped for this pack. Open risks:
  no continuous power rating published; whether the (probably three) sections can be separated and
  re-boxed; used-pack health (no confirmed sold prices). Research:
  [battery-options.md](battery-options.md) §Volt gen 2.
- **D22 update (2026-12-11, later): HV box moved to the rear, over the drive unit (layout B-V); B-V2
  is dropped.** The frame pass found the nose position put the box in the attenuator's crush zone
  and overlapping the 6'2" driver's feet, with HV cable running forward past the driver and back.
  George picked "Rear, over the drive unit" over "beside the footwell". Split 38/62 front/rear with
  driver (est.). The box now sits 10 mm above the drive unit (it overlapped it by 54 mm in the
  earlier B-V model), behind the rear damper-top cross tube, on the rear upper rails. **Radiator +
  fan in the nose (George 2026-12-11, "Radiator in the nose")**: ~8 kg with the longer hoses and
  coolant (est.), ahead of the bulkhead and above the attenuator; the HV box, DC-DC, 12 V and pump
  (~37 kg) stay at the rear. Split 40/60 with driver. Frame v5.1: proto-chassis/README.md.
- **D22 update (2026-12-11): crash box sized (George: "Let's do the crash box").** It replaces the
  earlier plan to buy a standard FSAE attenuator (§ Structure), which is sized for a ~300 kg car. A
  pre-crushed Hexcel CR III 5/32-5052-2.6 honeycomb block, 600 × 250 × 280 mm, absorbs 17.6 kJ at a
  93 kN mean (13.2 g). It sits on an aluminium sandwich anti-intrusion plate that spans the bulkhead
  side posts. The frame is designed for 118 kN. To test before building. Details:
  proto-chassis/README.md and crash_box.py.
- **D22 update (2026-12-11): torsional stiffness target ≥ 3,500 N·m/° (George: "target torsional
  stiffness above 3500")**, up from 1,500–3,000. Frame v5.3 after the weight pass: ~4,190 N·m/°,
  ~108 kg (86 kg of tube). The battery-bay floor X is dropped, with one straight crossmember across
  mid-bay under the pack (George; it replaced a corner-to-corner diagonal for better tray coverage),
  and the cockpit floor X kept (George). A 5052 tray, bonded and riveted under the bay floor tubes,
  closes the bay (George: 2 mm on 2026-12-11, 4 mm on 12-12 after the ground-strike check; 7.0 kg,
  dents at ~4.9–9.7 kN).
- **D22 update (2026-12-11): lights, blinkers and mirrors (George: "I would like to add lights and
  blinkers and mirrors to the car").** Track now, street later: DOT-marked lamps and CVC-compliant
  mirrors, so a later registration doesn't mean replacing them; the rest of R11 stays dropped. Plan:
  [build-plan.md](build-plan.md) §8. Lamp source: universal DOT LED lamps on frame brackets, not
  donor lamps; mirrors: race-style on stalks near the front hoop; switchgear: a dash switch panel
  (George, 2026-12-11).
- **D22 update (2026-12-11): space and welding (D7).** George first chose to outsource the frame,
  then, after the cost estimate (~$10,000–20,000 for a shop-built one-off), chose to weld it himself
  in his garage, which fits a small welding table. §4's plan stands: mild steel, laser-cut and
  notched tube, MIG, practice first. Fixtures and practice plan: [build-plan.md](build-plan.md).
- **D22 update (2026-12-11): run time (D9).** One 30-minute track session at full pace between
  charges (George). The lap-energy check (proto-chassis/lap_energy.py) gives ~13–15 min at full pace
  on the Volt pack's 14–16 kWh usable; 30 min needs a ~40 kW cap. George then chose two power maps:
  120 kW for autocross, ~80 kW for track (~18–20 min), planning on ~20-minute sessions; the Volt
  pack stays.
- **D22 update (2026-12-11): transport (R8).** Rent a car trailer per event (George).
- **D22 update (2026-12-11): budget (R10).** $50,000 cap, all in (George), up from $42,000; budget
  v3 ([build-plan.md](build-plan.md)) estimates ~$28,000–61,000, ~$44,000 in the middle.
- **D22 update (2026-12-12): drive unit and controller.** EV West's Model 3 rear drive unit starter
  kit with the EV Controls T2-C controller, $9,900 (George; 277–408 V, up to 220 kW, 88 kg), instead
  of a used unit with an AEM or open-source control board. Budget v3 moves to ~$36,000–67,000,
  ~$51,000 in the middle, about $1,000 over the cap.
- **D22 update (2026-12-13): driver fit (R1).** The single seater fits drivers 5'7"–6'2" (1702–1880
  mm); George, at 5'7", is the main driver. The frame stays sized around the 6'2" driver for
  helmet-to-hoop clearance. Adjustment is a **sliding pedal plate** bolted to the floor rails at
  several positions; the seat and harness stay fixed (George). Cockpit controls are modelled in the
  Python frame first, then sent to Onshape.
- **D22 update (2026-12-13): brakes, no booster.** Wilwood floor-mount pedal, two compact master
  cylinders and a balance bar on the sliding plate; no booster or vacuum pump (George). Master
  cylinder bores and pedal ratio are sized for the pedal force when the plate is modelled.
- **D22 update (2026-12-13): steering.** Keep the ND rack (it sets the tie-rod points the ND
  geometry was designed around), run with the electric assist off at first; a standalone EPS
  controller can be added later if the steering is too heavy (George). Column with U-joints to a
  quick-release wheel.
- **D22 update (2026-12-13): seat.** One fixed shell sized for the 6'2" driver, with moulded foam
  inserts for smaller drivers; the shell bolts to fixed frame tabs (George). The harness bar height
  is checked against both drivers' shoulder heights.
- **D22 update (2026-12-13): front bulkhead 140 mm forward.** Cockpit pass 1 (`cockpit.py`) found
  forward-mounted master cylinders hit the bulkhead by 50–125 mm across the pedal plate's range;
  George chose to move the bulkhead (and the crash box, plate and radiator ahead of it) forward
  rather than reverse-mount pedals or move the driver. Frame v5.4: 90.1 kg tube (+2.6), ~4,530
  N·m/deg, crash 299/305 MPa; car length ~3,580 mm (+140), mass and balance unchanged; the master
  cylinders clear by ~16 mm at the 6'2" setting.
- **D22 update (2026-12-14): seat 75 mm higher, legs flatter, for comfort.** George asked to
  optimise a little for comfort with aero and performance in mind, and accepted a slightly taller
  car. `seat_study.py` swept seat height, leg angle and recline; the pick is the seat floor 75 mm
  higher and the legs at 12° (was 20°), recline 28° unchanged. Hip angle 98° → 106° (est.),
  wheelbase 2,362 mm (+53), helmet and main hoop +75 mm (hoop top z 1,170), CG 350 mm (+8), about
  +0.2 s and +0.8% energy a lap (est.). Front hoop top and shoulder bar rise 75 mm with the driver.
- **D22 update (2026-12-14): hanging pedals.** Flatter legs put the pads 73 mm lower (z 498), too
  close to the floor plate for a floor pedal (95 mm arm). George chose hanging pedals first, with
  16° legs on floor pedals as the fallback if they proved too hard. The pedal box bolts on top of
  two carrier rails at the upper-rail height (z 700) and slides along them for the 5'7"–6'2" range,
  replacing the floor plate rails of 2026-12-13. Pedal arm ~257 mm, master cylinders on top of the
  box (top ~z 815, so the nose bodywork must clear it). Frame v5.6: 94.8 kg tube, ~119 kg with
  brackets, ~4,840 N·m/deg, crash 304/305 MPa, 2,000 N pedal load 103 MPa (all est.).

## References to gather (Phase 0)

- Current FSAE rulebook (SAE International) and FS Germany rules for comparison.
- Public team design reports and design-spec sheets.
- _Race Car Vehicle Dynamics_ (Milliken & Milliken) and _Tune to Win_ (Carroll Smith).
