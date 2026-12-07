# Road roadster: drivetrain, charging, chassis parts, body, registration

Research from 2026-12-06 for [design-spec.md](design-spec.md) R2, R11–R15 and D11–D14, after the
move to a two-seat road roadster (packaging draft 3,
[proto-chassis/README.md](proto-chassis/README.md)). Four web searches ran in parallel. **Most
figures are from search-result snippets or single retailer listings, marked (snippet); nobody was
contacted.** Treat prices and ratings as leads to confirm, not facts.

## 1. Drivetrain

**Current pick (track car):** Motenergy ME1616 + Sevcon Gen4 Size 6, chain to a diff.

- ME1616: 20 kW continuous, 55 kW peak (snippet,
  [Electric Motorsport](https://www.electricmotorsport.com/ev-parts/motors/brushless-pmac-ipm-motors/me1616-brushless-65hp-liquid-cooled-ipm-motor-24-120v.html)).
  The voltage ceiling conflicts across listings: 120 V, 150 V, and "up to 100 V"
  ([Thunderstruck](https://www.thunderstruck-ev.com/me1616.html)). No Motenergy datasheet found.
- Sevcon Size 6: 36–116 V operating
  ([Thunderstruck](https://www.thunderstruck-ev.com/sevcon-g8055.html)). No continuous rating at
  91–114 V or derating curve found.
- **For the road car:** holding 70–75 mph needs ~16–20 kW at the wheels (estimate), right at the
  motor's continuous rating. A 5-in-series Tesla pack is ~126 V when full, above the Sevcon's 116 V.
  So this drivetrain limits the pack to 4 in series (~91 V) and rules out DC fast charging (§2).

**Higher-voltage options** ([openinverter wiki](https://openinverter.org/wiki/Main_Page) lists the
units the hobby community controls):

| Unit                                                              | Price                                                                                                                                                                                                 | Mass                | Power                                                                         | Notes                                                                                                    |
| ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- | ----------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| Tesla Model 3 rear drive unit (motor + inverter + gearbox + diff) | ~$1,450 used ([eBay](https://ebay.com/itm/142999446963), snippet); €6,499 with controller ([EVShop](https://evshop.eu/en/electric-motors/295-tesla-model-3-drive-unit-with-controller.html), snippet) | ~80–90 kg (snippet) | 239 kW at ~400 V; "proportionally less power" at lower voltage (openinverter) | Controlled by board swap or CAN; openinverter logic board ~€350 ([shop](https://openinverter.org/shop/)) |
| Tesla Model S small drive unit                                    | not found                                                                                                                                                                                             | not found           | 180 kW                                                                        | Board swap                                                                                               |
| Nissan Leaf Gen2 EM57                                             | motor ~€550 (snippet); board €310                                                                                                                                                                     | not found           | 80/130 kW                                                                     | 300–400 V; motor only in the sources                                                                     |
| NetGain HyPer 9 HV + SME X144                                     | $6,030 ([EVWest](https://evwest.com/netgain-hyper9-hv-ac-motor-x144-controller-kit-144-volt), snippet)                                                                                                | ~55–60 kg + 4 kg    | 88 kW peak / 38 kW rated (conflicting listings)                               | 90–180 V; no gearbox; 6–8 week lead (snippet)                                                            |
| Cascadia PM100DX inverter                                         | $6,240, listed unavailable at EVWest (snippet)                                                                                                                                                        |                     | 300 A rms                                                                     | 160–360 V; inverter only                                                                                 |

## 2. Charging

- **AC (chosen):** 6.6 kW; a 53 kWh pack takes ~8.5–9 h with losses (arithmetic).
- **DC fast charging needs ≥ ~150–200 V.** Charger datasheets: Tritium PKM150 CCS 150–920 V, Siemens
  VersiCharge Ultra 175 200–920 V, ABB T54 50 kW at 150–500 V (all snippet); Tesla V3 conflicting
  ("180–500 V" vs "0–500 V"). A builder guide says packs under 144 V can't fast charge
  ([EV Builder's Guide](https://www.evbuildersguide.com/plugged-in-ev-charging/), snippet). **A
  ~91–114 V pack cannot use public DC chargers.**
- **DIY CCS controllers exist:** [Foccci](https://github.com/uhi22/foccci) (open hardware, parts
  ~€42; used on a Tesla Supercharger and on Alpitronic/ABB chargers); EVBMW ZombieVerter VCU (€750,
  CCS via a BMW i3 LIM, in development 2022, snippet). Orion BMS 2 documents CHAdeMO, not CCS. A
  Boxster conversion with a 36 kWh Tesla pack charges on CCS2, capped at 70 kW (snippet,
  [The Driven](https://thedriven.io/?p=154475)). No US homebuilt on EA/ChargePoint/EVgo found.
- **10 Tesla modules in series** (60 cells): ~228 V nominal, ~250 V full, ~200 V near empty
  (arithmetic). That clears 150 V chargers at any charge and 200 V chargers above roughly 10%.

## 3. Chassis parts (donor families)

| Donor                      | Bolt pattern    | Used by                                                                                               | Notes                                                                                                          |
| -------------------------- | --------------- | ----------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Subaru Impreza/WRX 2002–07 | 5×100 (snippet) | Factory Five 818 (mid-engine kit)                                                                     | 11.5" vented discs; Wilwood upgrade needs ≥ 17" wheels ([FF 818](https://www.factoryfive.com/?p=436), snippet) |
| Mazda MX-5 NA/NB           | 4×100           | Exocet; whole donor list public ([Exomotive](https://exomotive.com/exocet/donor-vehicle-information)) | Rack ~24" (forum); Wilwood 11.75" kits                                                                         |
| Lotus Elise/Exige S2       | not confirmed   |                                                                                                       | Alcon 288/308 mm rotors                                                                                        |
| Corvette C5/C6             | not found       |                                                                                                       | C5/C6 brakes interchange 1997–2013 (vendor claim)                                                              |

- **Steering:** Saturn Vue electric column with a manual rack is the common EPAS route (forum);
  racks longer than ~24" worsen bump steer (forum).
- **Springs:** QA1 stocks 130–300 lb/in; size for 25–30% compression at ride height
  ([QA1](https://qa1.net/resources/spring-rate/)).
- [Factory Five 818 manual](https://factoryfive.com/wp-content/manuals/818-manual.pdf) is the
  closest public reference build (mid-engine, space frame, donor parts).

## 4. Body

- **Bought kit body:** Superlite SL-C kit $56,100 (GRP, some Kevlar); Factory Five 818S from
  $10,990, hand-laid fibreglass (snippets). Neither matches the styling; no body-only prices found.
- **Own design:** CNC-milled foam bucks or moulds, then fibreglass. Cost evidence is thin: a CNC
  vendor claims $4,000–15,000 for a buck set
  ([StyleCNC](https://www.stylecnc.com/cnc-solutions/cnc-kit-car-build.html)), a UK forum ~£4,000 in
  foam and coating, a university report ~€32,000 for an Aston DBS buck (all snippet). Moulds
  machined straight from CAD can skip the plug
  ([CompositesWorld](https://compositesworld.com/articles/building-a-bigger-big-wheel), snippet). US
  foam-milling services: H3 (Los Angeles), General Plastics, 3ERP (quote only).
- **Mass:** no reliable full-body figure found; the model's ~39 kg fibreglass estimate stands.

## 5. Registration and insurance (California)

- SPCNS steps are in [venues.md](venues.md) and the DMV page. The first 500 applicants a year get a
  Certificate of Sequence (SB 100), which is about smog; EV treatment not confirmed. Builder
  accounts: CHP VIN appointments booked weeks to months out; CHP asks about donor ownership and who
  built the chassis (forum, old).
- **Insurance is the biggest risk to the stated use (commuting, school runs).** The most-named
  insurer for homebuilts, American Modern, was reported to require **no commuting**, a separate
  daily driver, a garage and ~3,000 mi/year (forum anecdote,
  [usa7s.net](https://usa7s.net/ips/topic/14248-insurance/page/2)). Hagerty reportedly won't cover a
  Caterham in California (forum); Hagerty Canada excludes inexpensive home-built kit cars. No EV or
  cost data found. **Confirm with insurers before committing the design to daily use.**

## 6. Mazda MX-5 ND subframes (D15)

Search 2026-12-06; most figures are snippets.

- **No public ND subframe dimensions, mounting-bolt positions, hardpoints, roll-centre or camber
  data, or halfshaft spline count were found.** They need the Mazda ND workshop manual (body
  dimensions section) or measuring a donor car.
- **The power plant frame (PPF)** ties the transmission to the diff nose
  ([Flyin' Miata](https://flyinmiata.com/blogs/news/whats-a-ppf-how-do-you-adjust-it)); the diff
  bolts to the rear subframe through one bushing each side. The drive unit replaces both, so its
  mounts carry the torque reaction the PPF used to.
- **Axle loads.** ND: ~1,060 kg curb (2,332 lb, [Moss](https://mossmiata.com/miata-mx5-2016-nd),
  snippet), ~53/47 (one listing; Mazda's stated target 50/50). GAWR 628 kg front, 620 kg rear
  ([Mazda owner's manual](https://www.mazdausa.com/static/manuals/2023/mx-5/contents/10020106.html)).
  This car with a driver: ~828 kg at 43/57 (road_layout.py, est.):

  | Per corner, with driver | ND (curb, est.) | This car (est.)          |
  | ----------------------- | --------------- | ------------------------ |
  | Front                   | ~280 kg         | ~178 kg (~36% lighter)   |
  | Rear                    | ~250 kg         | ~236 kg (about the same) |

  So ND rear springs and dampers are close to right, but the front needs ~35–40% softer springs for
  the same ride frequency: adjustable coilovers rather than stock front parts. Aftermarket ND
  springs run ~180–300 lb/in front, ~113–175 lb/in rear (Racing Beat, Progress, Swift, Flyin' Miata;
  snippets).

- **Drive unit to ND hubs:** EV West sells chromoly stub axles for the Tesla small drive unit ($750,
  not Miata-specific;
  [EV West](https://evwest.com/evw-ms-930c-tesla-930-stub-axle-conversion-kit-for-porsche-vw-and-others),
  snippet). No ND + Tesla build found. Forum warning: halfshaft plunge loads can damage a Tesla unit
  (snippet). NA/NC outboard splines are 26 (snippet); ND not found.
- **Used parts:** a complete ND-era rear end with open diff ~$250 (eBay listing, snippet); an ND
  rear subframe is listed at AH Parts (part N243-28-800E, no price). No ND front subframe price.
