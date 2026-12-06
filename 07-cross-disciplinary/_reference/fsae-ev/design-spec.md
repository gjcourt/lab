# Scratch-built electric FSAE-style car: design spec (draft 0)

Status: **draft 0, 2026-12-05.** Starting point for discussion. Every number marked _(target)_ is an
initial target taken from typical FSAE EV practice, not a calculation, and every rule reference must
be checked against the current FSAE rulebook before it drives a design choice. Decisions that are
George's are listed in [Open decisions](#open-decisions) and are not assumed anywhere else.

Companion: [used-car price survey](used-car-price-survey.md) (buy vs build).

## 1. Purpose and scope

A single-seat, open-wheel electric racer with real suspension (unequal-length double wishbones),
sized like a Formula SAE car, for **track days, autocross, and closed courses**. Not road-legal and
not intended to be.

**In scope:** chassis, suspension, steering, brakes, electric powertrain, accumulator (battery),
vehicle control and data logging, safety systems, a build plan, and verification.

**Out of scope for v1:** aerodynamics (wings, undertray), carbon monocoque, torque vectoring /
multi-motor, driverless, and competing in an FSAE event (that needs a university team).

### Design philosophy

1. **The FSAE EV rulebook is the safety baseline.** Not because the car will compete, but because
   the rules encode decades of lessons on roll structure, impact protection, brakes and high-voltage
   (HV) safety. Deviate only deliberately, and write down why.
2. **Buy the hard-to-validate parts, build the rest.** Motor, inverter, BMS, insulation monitor,
   differential and rod ends are bought. Frame, suspension, uprights, accumulator enclosure, wiring
   and control software are built.
3. **Simple first, fast later.** Steel space frame, one motor, chain drive, no aero. Each can be
   upgraded once the car runs.
4. **Every safety-critical part gets a calculation or a test before the car moves.**

## 2. Top-level requirements

| ID  | Requirement                                                                                  | Target / note                                                    |
| --- | -------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| R1  | Fits one driver of George's size, with helmet clearance to the roll-hoop line per FSAE rules | Driver measurements needed (Open decision D6)                    |
| R2  | Runs a ~20 min track session or a full autocross day on one charge                           | Sets pack energy (§7); _(target)_ 5–7 kWh                        |
| R3  | Wheelbase and track in FSAE range                                                            | _(target)_ wheelbase ~1550 mm (FSAE min 1525 mm), track ~1200 mm |
| R4  | Vehicle mass without driver                                                                  | _(target)_ ≤ 250 kg                                              |
| R5  | Four-wheel hydraulic brakes, two independent circuits, able to lock all four wheels          | FSAE brake test                                                  |
| R6  | Every HV safety function in §8 implemented and tested before first power-up                  | Hard gate                                                        |
| R7  | Logs all vehicle signals to onboard storage and streams a live subset                        | George's strength; see §9                                        |
| R8  | Transportable on a small trailer; two people can push it                                     |                                                                  |
| R9  | Maintainable at home: no exotic tooling for routine work                                     |                                                                  |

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

## 4. Chassis

- **Type:** steel tube space frame. Material and minimum tube sizes per FSAE rules (4130 chromoly or
  mild steel at the rule-specified sizes).
- **Structure:** main hoop, front hoop and bracing, front bulkhead with impact attenuator, side
  impact structure, firewall between driver and accumulator.
- **Design method:** CAD the frame as a node/tube model, run a torsional-stiffness FEA (target
  _(target)_ 1500–3000 N·m/deg, typical for FSAE steel frames), and check that suspension pickup
  points land on nodes.
- **Fabrication:** fishmouth-notched tubes, tacked on a flat fixture table, then TIG welded. Welding
  skill is the critical path: learn and practice on coupons first (Phase 1).
- **Impact attenuator:** buy a standard FSAE attenuator design or use a rules-approved standard part
  rather than designing and crash-testing one.

## 5. Suspension and steering

- **Type:** unequal-length double wishbone, pushrod-actuated bellcranks to coilovers, all four
  corners. Pullrod at the rear is an option for packaging; decide in CAD.
- **Wheels and tires:** 10" or 13" (Open decision D3). 10" saves mass and suits tight autocross; 13"
  gives more brake packaging room and tire choice.
- **Geometry targets** _(starting points, to be set in a kinematics tool)_: roll center slightly
  above ground at front and rear, static camber about −1° to −2°, camber gain to keep the tire flat
  in roll, minimal bump steer, Ackermann somewhere between parallel and full.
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
- **Energy:** _(target)_ 5–7 kWh, sized from R2. Pouch or cylindrical lithium cells in segments,
  each segment within the FSAE per-segment voltage and energy limits so the pack can be handled
  safely during assembly.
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

| Phase | Work                                                                                                  | Exit                                                    |
| ----- | ----------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| 0     | Read the FSAE rulebook and team design reports; decide D1–D7; buy-vs-build decision with price survey | Decisions recorded; budget v1                           |
| 1     | Learn TIG welding and tube notching; set up workspace and fixture table                               | Passing practice welds (cut and inspected)              |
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

Not costed yet. To be built bottom-up in Phase 0 from real quotes. Expect the accumulator cells and
the motor/inverter pair to be the largest lines. The used-car survey sets the comparison point.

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

- **D1. Accumulator voltage:** low HV (~100–150 V, higher current) or high HV (300–600 V, FSAE
  norm)?
- **D2. Motor/inverter:** new FSAE-class axial-flux pair, or used EV parts?
- **D3. Wheel size:** 10" or 13"?
- **D4. Rules posture:** follow the FSAE EV rules wherever they apply, or treat them as guidance?
- **D5. Venues:** which autocross / track-day organizations, and do they accept a homebuilt EV?
- **D6. Driver fit:** George's measurements for the driver model (height, seated height, leg length,
  shoulder width).
- **D7. Workspace and tools:** where is it built, and which tools already exist?
- **D8. Buy vs build:** decided after the price survey. A used car could also be a reference to
  study, or a donor for parts.

## References to gather (Phase 0)

- Current FSAE rulebook (SAE International) and FS Germany rules for comparison.
- Public team design reports and design-spec sheets.
- _Race Car Vehicle Dynamics_ (Milliken & Milliken) and _Tune to Win_ (Carroll Smith).
