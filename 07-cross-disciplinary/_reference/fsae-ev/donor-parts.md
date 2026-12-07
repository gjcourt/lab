# Donor parts map: Mazda MX-5 ND and Tesla Model S

George, 2026-12-06: "If we're borrowing from the model S and mx-5 then we can borrow as much from
them as possible ... As much where it makes sense." This is the working list: what comes from which
donor, why, and what each reused part needs to work outside its own car. Priorities from design-spec
§1: maintainability, safety, performance, efficiency.

Sources: the ND workshop manual (MGSS, 2022 MX-5 ND, saved locally for personal reference; section
names below are the manual's), road-car-research.md, hv-systems-options.md. Items marked _(check)_
are unverified.

## Rule of thumb

Borrow a donor system when (1) it is a complete, tested assembly, (2) it can run without the rest of
its car, or with a small controller in front of it, and (3) parts stay in the donor's catalog. Don't
borrow parts that dictate the body's look (headlights, tail lights, doors) unless George wants that
look, or parts tied to the donor's crash structure (air bags).

## Mazda MX-5 ND

| System                                         | Borrow                                                    | Manual section                                        | Works standalone?                                                            | Notes                                                                               |
| ---------------------------------------------- | --------------------------------------------------------- | ----------------------------------------------------- | ---------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| Front and rear suspension                      | **Yes**: subframes, arms, knuckles, hubs, links, bushings | Suspension > Front/Rear Suspension                    | Yes (mechanical)                                                             | D15; bolt-in subframes. Front springs ~35–40% softer than ND (road-car-research §6) |
| Brakes, calipers, discs                        | **Yes**                                                   | Brakes > Conventional Brake System                    | Yes                                                                          | Single-piston or Brembo 4-pot fronts both exist                                     |
| Brake booster + **electric vacuum pump (EVP)** | **Yes**                                                   | Brakes > (EVP Control Unit)                           | Needs 12 V and its control unit _(check what it needs on CAN)_               | An EV has no engine vacuum; the ND already carries an electric pump                 |
| ABS/DSC hydraulic unit                         | **Likely**                                                | Brakes > Dynamic Stability Control                    | Needs wheel-speed sensors and CAN from other modules _(check)_               | Keeps ABS (safety); may need CAN emulation                                          |
| Parking brake                                  | **Yes**                                                   | Brakes > Parking Brake System                         | Yes (cable)                                                                  |                                                                                     |
| Steering rack (EPS) and column                 | **Yes**                                                   | Steering > Electric Power Steering (EPS)              | EPS CM needs vehicle-speed and engine-running signals on CAN _(check)_       | Comes with the front subframe; ND lock 37°42′ inner / 32°06′ outer                  |
| Pedal box, steering wheel                      | **Yes**                                                   | Brakes; Steering                                      | Yes                                                                          | Steering-wheel air bag: see Restraints below                                        |
| Seats, seat belts                              | **Yes**                                                   | Body and Accessories > Seats; Restraints > Seat Belts | Yes                                                                          | Belts need anchor geometry from our frame (R12)                                     |
| Wheels and tires                               | **Yes**: 17×7 J, inset 45, 4×100, 205/45R17               | Suspension > Wheels and Tires                         | Yes                                                                          | Manual's spec matches the model's assumption                                        |
| Wipers, washer, windscreen glass               | **Maybe**                                                 | Glass/Windows/Mirrors; Wiper/Washer System            | Yes (12 V)                                                                   | Reusing the ND screen fixes the A-pillar shape (styling call for George)            |
| Mirrors, horn, switches                        | **Yes**                                                   | Glass/Windows/Mirrors; Lighting                       | Yes (12 V)                                                                   |                                                                                     |
| Instrument cluster                             | **Maybe**                                                 | Instrumentation/Driver Info.                          | Needs CAN from the PCM and BCM _(check)_                                     | Alternative: a standalone EV display                                                |
| BCM, power distribution                        | **Maybe**                                                 | Control System; Power Systems                         | Ties many 12 V functions together; CAN-dependent _(check)_                   | Simpler: a standalone 12 V PDM                                                      |
| Heater/A-C box (blower, ducts)                 | **Maybe**                                                 | HVAC > Basic System, Control System                   | Blower and controls are 12 V; heat must come from an electric heater (Tesla) |                                                                                     |
| Headlights, tail lights                        | **George's call**                                         | Lighting Systems                                      | Yes (12 V)                                                                   | They set the face of the car; Evija-like styling probably wants its own             |
| Air bags                                       | **No**                                                    | Restraints > Air Bag System                           | Crash sensing is tuned to the ND body                                        | Not reusable safely in a different structure                                        |
| Engine, transmission, fuel, exhaust, PCM       | **No**                                                    | Engine; Transmission/Transaxle                        | —                                                                            | Replaced by the Tesla drive unit                                                    |
| Differential, propeller shaft, PPF             | **No**                                                    | DriveLine/Axle > Differential                         | —                                                                            | The drive unit replaces them; ND rear hubs and outer CVs stay                       |

## Tesla Model S

| System                                            | Borrow        | Works standalone?                                                       | Notes                                                             |
| ------------------------------------------------- | ------------- | ----------------------------------------------------------------------- | ----------------------------------------------------------------- |
| Small drive unit (motor, inverter, gearbox, diff) | **Yes** (D2)  | With the AEM SDU board + VCU200                                         | road-car-research.md §1                                           |
| Battery modules ×10                               | **Yes** (D14) | With Orion BMS 2                                                        | Remove Tesla monitor boards                                       |
| Coolant pumps, valves, hoses                      | **Likely**    | 12 V PWM pumps are common in EV swaps _(check)_                         | One loop for drive unit + battery                                 |
| Radiator + fan                                    | **Maybe**     | Yes                                                                     | Size to ~2 kW (est.); a smaller universal unit may package better |
| Electric A/C compressor, PTC cabin heater         | **Likely**    | Need CAN or a control board _(check)_                                   | Gives the ND HVAC box heat and A/C                                |
| Onboard charger (Gen2/Gen3)                       | **Maybe**     | Open-source control exists; Gen2 unreliable below ~200 V (openinverter) | Elcon HK-LF chosen for now (D16)                                  |
| DC-DC converter                                   | **Maybe**     | Needs enable + 12 V present _(forum)_                                   | Brusa chosen for now (D16)                                        |
| Charge port                                       | **Maybe**     | NACS/J1772 inlet                                                        | With DC fast charging later                                       |
| HV contactors, fuses, junction box                | **Maybe**     | Yes                                                                     | Compare with EV200/FWH parts in D16                               |

## What this means for the build

- Two donor cars' worth of parts: an ND (accident-damaged, front and rear intact) and a Model S
  (battery modules + small drive unit + thermal parts). Buying whole wrecks may beat parts one by
  one.
- The integration work concentrates in one place: a **VCU on CAN** that gives the ND's EPS, DSC, EVP
  and cluster the messages they expect, and runs the Tesla drive unit. The AEM VCU200 (D16) is the
  candidate; what each Mazda module needs on CAN is the next thing to confirm.
