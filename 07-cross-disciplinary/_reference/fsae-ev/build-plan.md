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
| Frame               | v5.3 beam model: ~109 kg plus a 7 kg bay tray (4 mm), ~4,270 N·m/°, every load case and the frontal crash pass (linear)                                 |
| Crash structure     | Honeycomb crash box and sandwich anti-intrusion plate sized on paper                                                                                    |
| Suspension, brakes  | MX-5 ND subframes, uprights, hubs and brakes, 17" wheels (D15)                                                                                          |
| Battery             | Volt gen 2 pack, re-boxed, GM's own BMS (BECM)                                                                                                          |
| Not designed at all | Body, cockpit controls, seat and harness mounts, HV box contents, cooling loops, LV system, lights and mirrors                                          |

## Remaining design work

In rough order: each block needs the ones above it. Decisions are asked one at a time.

### 1. Decisions still open from D22

- ~~Run time~~ **first decided (George, 2026-12-11): one 30-minute track session at full pace**
  between charges (autocross is then easy). **The energy check (2026-12-11,
  `proto-chassis/lap_energy.py`) says the pack can't do it at full pace:** on a representative
  3-mile course the car uses ~2.6 kWh a lap (63 kW average), so 14–16 kWh usable lasts **~13–15
  min** at full pace (the earlier 20–30 min guess was too high). Capping power stretches it: 80 kW
  ~18–20 min, 60 kW ~22–25 min, 40 kW ~30–35 min (+26 s a lap). Heat at full pace (est.): ~6 kW in
  the pack and ~8 kW in the drive unit and inverter. **Decided again (George, 2026-12-11): two power
  maps.** Full 120 kW for autocross; a ~80 kW track map for ~18–20 min, and plan on ~20-minute track
  sessions instead of 30. The Volt pack stays. Cooling is sized for the track map: ~3 kW from the
  pack and ~6 kW from the drive unit and inverter (est.), against ~6 + 8 kW at full pace.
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
- ~~Budget~~ **decided (George, 2026-12-11): $50,000 cap, all in** (raised from the road car's
  $42,000). Budget v3 below put the single-seat car at ~$28,000–61,000, ~$44,000 in the middle. With
  the EV West drive unit kit (2026-12-12) it is ~$36,000–67,000, ~$51,000 in the middle: about
  $1,000 over the cap, so one of the levers below is needed.

All the D22 decisions are now closed; Phase 0 is done except finding real prices.

### 2. Source and measure the big donor parts

The frame is built around estimated shapes. Before it is frozen:

- Buy the **Tesla small drive unit** and measure its mounts and envelope (the model uses a box).
- Buy the **Volt gen 2 pack**: check its health, find out whether its sections can be separated and
  re-boxed, and measure them (the model uses one 520 × 1,000 × 460 mm block).
- Buy or measure the **ND subframes**: the rear crossmember and the front crossmember height are
  estimates, and the footwell ties clear the front one by only millimetres.
- ~~Choose how the drive unit is controlled~~ **decided (George, 2026-12-12): EV West's Model 3 rear
  drive unit starter kit with the EV Controls T2-C controller, $9,900.** George is comfortable
  tuning, but the kit takes out the hardware risk (a used unit of unknown condition, and inverter
  failures on an unproven control board) on his first HV system. Ask EV West before ordering whether
  the unit is new or used and tested, whether the T2-C can switch between the two power maps and cap
  power near the pack's ~120 kW, and whether coolant and oil-pump control are included.

#### Sourcing round 1 (2026-12-12)

A web search for prices and conversion notes, done before anything is bought. These are asking
prices from sellers' pages, not quotes. Anything taken only from a search-result snippet is marked
_snippet_; nothing has been checked with a seller.

| Part                                | Option                                                                              | Price         | What we know / what's open                                                                                                                                                                                                                                                |
| ----------------------------------- | ----------------------------------------------------------------------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Volt gen 2 pack                     | Salvage pack from a wrecked Volt                                                    | ~$2,500–6,000 | Blog estimate, no listing found. The BECM (the pack's own controller) sits inside the pack, so a whole pack normally includes it.                                                                                                                                         |
| Volt gen 2 pack                     | Remanufactured, Greentec Auto                                                       | $7,999        | 36-month warranty ([page](https://greentecauto.com/product-category/chevrolet/volt/volt-2016-2019)). Doesn't say whether the BECM and harness are included.                                                                                                               |
| Pack controller (BMS)               | Keep the stock BECM                                                                 | $0            | Forum builders have run it in a standalone pack by powering its front connector. A replacement BECM needs GM software, and NHTSA investigated BECM faults on 2016–19 Volts (PE23-002, reported closed in 2025).                                                           |
| Pack controller (BMS)               | Aftermarket BMS                                                                     | not priced    | Gen 2 modules have no boards of their own, so any BMS wires to every cell group. SimpBMS was gen 1 only in the threads found; one gen 2 build used Thunderstruck.                                                                                                         |
| Tesla small drive unit              | Used, bare                                                                          | ~$1,450       | One stale eBay listing for a Model 3 rear drive unit (_snippet_). No sold prices found.                                                                                                                                                                                   |
| Tesla small drive unit + controller | EV West starter kit, Model 3 rear DU, EV Controls T2-C                              | $9,900        | 277–408 V, up to 220 kW, 88 kg; includes the controller, pedal, axles and pre-charge parts ([page](https://evwest.com/tesla-model-3-rear-drive-unit-starter-kit-ev-controls-t2-c-controller)). New or used not stated.                                                    |
| Drive unit controller               | AEM SDU board 30-8403 + AEM VCU                                                     | ~$1,000 + VCU | Board ~$990–1,130 at resellers. The VCU300 is ~$3,500–4,200 (_snippet_); whether the cheaper VCU200 pairs with it is unconfirmed. "Drive-mode switches" are listed, but two power maps aren't stated. One seller says the board isn't for sale in California (_snippet_). |
| Drive unit controller               | Open-source board (Damien Maguire's SDU board, stm32-sine firmware)                 | not priced    | Supports the Model S/X small drive unit, front and rear. A Model 3/Y open board is still in development.                                                                                                                                                                  |
| ND corners                          | Redline Auto Parts, used: front knuckle with arms ×2, rear knuckle, hub and arms ×2 | ~$1,400       | Rear $299.99 (fetched, [page](https://www.redlineautoparts.com/mazda-miata/2016-2022-nd-mx-5-miata/2016-2021-mazda-mx5-miata-driver-rear-spindle-hub-w-control-arms-35k-nd039)); front $399.99 (_snippet_). Low-mileage donors. Some arms don't fit 2022+ cars.           |
| ND steering rack                    | Redline, used, with motor                                                           | $799.99       | _Snippet._ It's an electric rack; the car would need its motor powered or removed.                                                                                                                                                                                        |
| ND donor car                        | Salvage auction (Copart)                                                            | ~$1,750–7,500 | Prices from auction aggregator sites, not Copart's own records. A California buyer without a dealer licence needs a broker, except on "No License Required" lots. Fees are ~8–10% plus a gate fee and transport.                                                          |

**What this changes in budget v3.** Mostly nothing: the pack, the bare drive unit and the ND parts
fall inside their existing ranges. Two things move:

- **Drive unit route.** A bare used unit plus the AEM board and a VCU300 comes to ~$5,500–7,000. EV
  West's $9,900 kit is the plug-and-play option and replaces three budget lines (drive unit, board,
  VCU) plus some of the axle line. The open-source board is cheapest but asks the most of George's
  time. **George chose the kit (2026-12-12);** budget v3 below now carries it.
- **Donor ND versus separate parts.** About $2,200 buys the four corners and the rack from Redline,
  before brakes. A salvage ND at ~$1,750–7,500 plus fees also brings brakes, pedals, wheels and the
  subframes, and the rest resells (Redline asks $3,000 for a used 2.0 long block). There's no
  sold-price data yet for the engine, gearbox or interior, so the net cost is still open. **George,
  2026-12-12: price it out first** — watch a few salvage auctions and pull eBay sold prices for the
  2.0 engine, 6-speed gearbox, seats and top before choosing.

**Still open before buying:** ask the drive unit kit and pack sellers what's included and whether
it's new or used; confirm with AEM whether two power maps and California sale are supported; check
eBay sold listings by hand (the search tools couldn't reach them); confirm the ND knuckle materials
and bolt pattern (fitment sites give 4×100, 54.1 mm bore) from a Mazda source; check a pack donor's
VIN at nhtsa.gov/recalls.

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

## Budget v3 (2026-12-11)

Rebuilt for the single-seat car: Tesla small drive unit, Volt gen 2 pack, ND suspension, a frame
George welds himself. It replaces spec §12's v2 table, which priced the earlier FSAE-size car. These
are listing prices and estimates, not quotes: used-part prices are asking prices, and lines marked
_est._ have no source yet.

| Area       | Line                                                                                          | Low     | High    | Basis                                                                     |
| ---------- | --------------------------------------------------------------------------------------------- | ------- | ------- | ------------------------------------------------------------------------- |
| Powertrain | EV West Model 3 rear drive unit starter kit, EV Controls T2-C (decided 2026-12-12)            | $9,900  | $9,900  | EV West listing, 2026-12-12; includes controller, pedal, 2 axles          |
| Powertrain | Halfshafts or adapters, kit axles to ND hubs                                                  | $500    | $1,800  | _est._; depends on what the kit's axles fit                               |
| Battery    | Volt gen 2 pack, used                                                                         | $1,500  | $4,000  | eBay asking $1,000–3,000; repair-trade salvage $2,500–6,000               |
| Battery    | Re-box: enclosure, mounts, cooling plumbing, harness                                          | $800    | $2,000  | _est._                                                                    |
| HV         | IMD, contactors, main fuse, precharge, MSD, BSPD, TSAL, shutdown buttons, inertia switch      | $1,700  | $2,600  | hv-systems-options.md (EV200s ~$480, fuse ~$350–500, IMD _est._ $300–500) |
| HV         | HV cable, lugs, conduit                                                                       | $300    | $700    | _est._                                                                    |
| HV         | Charger, 6.6 kW for a ~355 V pack, and inlet                                                  | $800    | $1,800  | hv-systems-options.md (6.6 kW units ~$730–1,820)                          |
| HV         | DC-DC and 12 V LiFePO4                                                                        | $450    | $800    | 220–450 V DC-DCs ~$390–425 (hv-systems-options.md); battery _est._        |
| Cooling    | Pump, radiator, fan, hoses, reservoir                                                         | $500    | $900    | hv-systems-options.md _est._, longer hoses to the nose                    |
| Frame      | Tube, laser cutting and notching, bent hoops                                                  | $2,000  | $4,000  | _est._                                                                    |
| Frame      | Build board, fixtures, welding consumables                                                    | $500    | $1,500  | _est._                                                                    |
| Frame      | Sheet aluminium: bay tray, firewall, floors; rivets, adhesive                                 | $200    | $500    | _est._                                                                    |
| Frame      | Crash box: honeycomb, anti-intrusion plate, crush test                                        | $1,000  | $3,000  | _est._; no current honeycomb price found, test cost unknown               |
| Chassis    | ND subframes, arms, knuckles, hubs, brakes (used)                                             | $1,500  | $3,500  | eBay single ND parts $50–620 each; no complete ND subframe price found    |
| Chassis    | Coilovers and softer front springs                                                            | $1,300  | $2,200  | BC Racing BR (ND) $1,195; Fortune Auto 500 ~$1,800–1,925                  |
| Chassis    | Steering: rack, column, U-joints, quick-release hub, wheel                                    | $500    | $1,300  | Kaz rack $850, QR hub ~$123 (chassis-parts-options.md); ND rack _est._    |
| Chassis    | Pedal box, master cylinders, lines, bias bar, pressure sensors, vacuum pump                   | $800    | $1,400  | Wilwood pedal ~$400 (chassis-parts-options.md); rest _est._               |
| Chassis    | Wheels, 17" (4)                                                                               | $1,100  | $1,800  | Enkei RPF1 17" 4x100 ~$280–300 each                                       |
| Chassis    | Tyres, 200-treadwear track tyres (first set)                                                  | $800    | $1,000  | Falken RT660+ 17" ~$214 each                                              |
| Cockpit    | Seat, 6-point harness, head restraint, mounts; fire extinguisher                              | $600    | $1,500  | harness ~$140–170 (chassis-parts-options.md); rest _est._                 |
| LV         | Dash, logger, CAN tools, fuse/relay box or power module, harness, pedal sensors, switch panel | $1,000  | $2,500  | _est._                                                                    |
| LV         | DOT lamps, mirrors, brackets                                                                  | $300    | $800    | _est._                                                                    |
| Body       | Panels, nose, sidepods (not designed)                                                         | $500    | $2,500  | _est._                                                                    |
|            | **Parts**                                                                                     | ~28,500 | ~52,000 |                                                                           |
|            | **Parts + 15% contingency**                                                                   | ~32,800 | ~59,800 |                                                                           |

**Outside the parts total:**

- **Tools, ~$2,300–3,800:** MIG welder, gas and wire (~$1,400, George's price, 2026-12-05); grinder,
  clamps, magnets and a cross-line laser; HV-rated tools, gloves, a CAT III meter and an insulation
  tester; a MIG class (cost to check). George owns a welding helmet, gloves and jacket.
- **Driver gear, ~$1,200–3,000 (est.):** helmet, head-and-neck restraint, suit, gloves and shoes, if
  not already owned.
- **Running costs per event, not costed:** trailer (and tow vehicle) rental, entry (SCCA SF Region
  Solo $60/day in 2026, plus membership), tyre wear.

**All in: ~$36,000 (low) to ~$67,000 (high); the middle of every range comes to ~$51,000, about
$1,000 over the $50,000 cap** (it was ~$44,000 before the drive unit kit, 2026-12-12). The spread is
mostly used-part condition (pack, ND parts), the crash box test, and the body, which isn't designed.

**Levers if it runs high:**

- Buy a damaged ND as a parts donor: subframes, arms, knuckles, hubs, brakes, rack, pedals and
  wheels in one purchase, reselling the rest (price not researched).
- BC Racing coilovers rather than Fortune Auto (~$600 less); used wheels.
- A minimal first body (nose and side panels only), with the rest later.

## Build phases

| Phase | Work                                                                                             | Exit                                                          |
| ----- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------- |
| 0     | Close the D22 decisions (all closed 2026-12-11); real prices for the big used parts              | Decisions recorded; budget v3                                 |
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
