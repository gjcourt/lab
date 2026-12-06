# Motor and controller options (2026-12-05)

Analysis for spec Open decision D2, against the chosen battery: **4 Tesla Model S modules, ~91 V
nominal, ~79 V empty, ~101 V full** ([battery-options.md](battery-options.md)). Selection follows
principle 5: economy, availability, maintainability. Web survey 2026-12-05; vendor prices are
undated page snapshots, _(snippet)_ marks search-summary-only data, and performance figures marked
_(est.)_ are my calculations, not vendor ratings.

## What the car needs _(est.)_

347 kg with driver (packaging model), 521 mm tires, CdA ~0.8 m², gearing for ~130 km/h.

- **Traction limit:** ~3,000 N at the rear wheels (~0.9 g). Motor torque beyond that is wasted at
  low speed.
- **Continuous:** ~12 kW to hold 100 km/h; lapping averages ~15 kW (§7.1). A motor/controller with
  ~20 kW continuous covers 30–60 min sessions.
- **Peak:** 35–65 kW decides how quick it feels (0–100 km/h ~6 s at 35 kW, ~4.7 s at 45 kW, ~3.7 s
  at 65 kW).

## Candidates

| Option                                              | Voltage fit at 79–101 V                                                              | Peak / continuous                                                         | Mass                        | Price (sourced)                                                                   | Verdict                   |
| --------------------------------------------------- | ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------- | --------------------------- | --------------------------------------------------------------------------------- | ------------------------- |
| **Motenergy ME1616 + Sevcon Gen4 Size 6 (72/80 V)** | Motor rated 48–150 V (max 120 V). Sevcon working limits 39–116 V; no cutback 50–96 V | Motor 55 kW peak, 20 kW rated, 134 Nm; Sevcon 550 A (2 min) / 210 A (1 h) | Motor 53 lb; Sevcon 4.6 kg  | Motor $1,280; Sevcon S6 $1,295; system "as low as" $2,540                         | **Recommended**           |
| NetGain HyPer 9 + SME AC-X1 (120 V)                 | HyPer 9 rated 62–130 V                                                               | 95 kW peak, 235 Nm; 38 kW for 60 min                                      | 130 lb motor, 9 lb inverter | X1 kit not priced; 9HV + X144 kit $6,030 (EV West); go-ev base $4,300 _(snippet)_ | Runner-up: more power     |
| NetGain HyPer 9**HV** + X144                        | **No:** 90–180 V input, our pack empties to 79 V                                     | —                                                                         | —                           | $6,030                                                                            | Only with 5–6 modules     |
| Used Zero Z-Force 75-7 + Sevcon Gen4 S6             | Zero is a ~100 V system _(snippet)_                                                  | ~52 kW, 157 Nm peak; continuous not found                                 | not found                   | ~$1,750 pair, used, forum listing                                                 | Cheapest, least supported |
| EMRAX 208 (LV)                                      | Needs ~170 V for peak power; roughly half at 91 V _(est.)_                           | 86 kW / 52 kW at rated voltage                                            | ~10 kg                      | not found; current models being phased out _(snippet)_                            | No: voltage, no inverter  |
| QS 138/180 + Fardriver ND96xxxx                     | 72–96 V class                                                                        | specs "pretty much non-existent" (forum)                                  | —                           | QS138 ~$649; ND961800 ~$550–1,537 _(snippet)_                                     | No: undocumented          |
| Salvage OEM (Leaf EM57, Tesla, i3)                  | **No:** need roughly 240 V+ _(forum)_                                                | 110+ kW at OEM voltage                                                    | heavy                       | cheap                                                                             | No: wrong voltage         |

Sources for the voltage and current ratings of the Sevcon Gen4: its product manual (Rev. 3.3),
"Input voltage" and "Output ratings" tables.

## Recommendation: Motenergy ME1616 + Sevcon Gen4 Size 6

- **Cheapest supported pair** at ~$2,540–3,800 for motor, controller and harness, sold by several US
  EV-conversion vendors (Electric MotorSport, Thunderstruck). Made to order, up to 4 weeks.
- **Light:** ~24 kg motor and ~5 kg controller, vs ~59 kg for the HyPer 9. In the packaging model
  this takes the car to **~267 kg without driver** and **50/50 weight distribution** (side-pod
  layout).
- **Liquid-cooled motor** with a 20 kW continuous rating, matching the 30–60 min goal. The
  controller needs the manual's finned heatsink (~330 × 280 mm) for its 1-hour rating.
- **CANopen controller with regen.** Sevcon Gen4 is a CANopen device (configured and logged over
  CAN) and supports regenerative braking, which fits the VCU and logging plan (§9).
- **Performance _(est.)_:** ~4.7 s 0–100 km/h at ~45 kW; ~6 s if it only manages 35 kW at our
  voltage. Gear ratio ~6:1 for 130 km/h at 8,000 rpm. The real peak at ~91 V must be confirmed with
  the vendor (the 55 kW rating may be at a higher voltage).

### Voltage match: charge to ~96 V

The Sevcon 72/80 V model runs without cutback up to **96 V** and stops at **116 V**. A full pack is
~101 V, so **charge to 4.0 V per cell** (24 cells × 4.0 V = 96 V). That gives up about 8% of
capacity (still ~19 kWh) and is gentler on used cells. Empty, 79 V is well inside the 50 V floor.

### When to choose the HyPer 9 instead

If ~45 kW feels slow after driving it, the HyPer 9 + X1 roughly doubles peak torque and gives ~65 kW
_(est.)_ on the same pack, for ~35 kg more and roughly twice the cost. The mounts and chain line can
be designed to fit either.

## Open items

- Confirm ME1616 peak power and top speed at 79–96 V with the vendor.
- Confirm ME1616 drive-system price and lead time (pages conflict: $2,540 vs $3,750–3,815).
- Price the HyPer 9 + X1 120 V kit.
- Choose the CAN interface details (CANopen object dictionary, DBC) for the VCU (§9).

## Sources

- [Electric MotorSport: ME1616](https://electricmotorsport.com/me1616-pmac-water-cooled-motor.html)
- [Electric MotorSport: ME1616 drive system](https://electricmotorsport.com/me1616-liquid-cooled-motor-drive-system-2.html)
- [Thunderstruck: Sevcon Gen4](https://www.thunderstruck-ev.com/sevcon-g8055.html)
- [Sevcon Gen4 product manual Rev 3.3](https://www.e-kart.fr/images/stories/technique/SEVCON/gen4-product-manual-v3-3.pdf)
- [NetGain HyPer 9](https://www.go-ev.com/motors-hyper.html)
- [EV West: HyPer 9HV + X144 kit](https://evwest.com/netgain-hyper9-hv-ac-motor-x144-controller-kit-144-volt)
- [EV West: HyPer 9 + X1 120 V kit](https://evwest.com/netgain-hyper9-ac-motor-x1-controller-kit-120-volt)
- [EMRAX 208](https://emrax.com/e-motors/emrax-208/)
- [Endless Sphere: Zero 75-7 + Sevcon Size 6](https://endless-sphere.com/sphere/threads/75-7-motor-and-sevcon-size-6-controller.121708/)
- [E Smart Way: Fardriver ND961800](https://e-smartway.com/products/siaecosys-fardriver-nd961800-nd721800-bldc-800a-10-15kw-high-power-electric-motorcycle-controller-with-regenerative)
