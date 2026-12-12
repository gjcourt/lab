# Battery options (2026-12-05)

Analysis for spec §7 (Open decision D1/D2). Requirement: **≥ 10 kWh** (30 min floor), ~19 kWh nice
to have (60 min); peak ~50–80 kW, continuous ~15–25 kW (§7.1 estimates); chosen for economy,
availability and maintainability (principle 5).

Data came from a web survey on 2026-12-05. Several vendor sites blocked fetches, so some prices are
from search snippets and undated; those are marked _(snippet)_. Pack-level figures (series counts,
kWh, current, mass) are **my arithmetic from the module specs**, before enclosure, wiring and BMS
(add roughly 15–25% mass).

## Candidates

| Option                                    | Module / cell (sourced)                                                                            | Price (sourced)                                                    | Notes                                                                                                       |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------- |
| **A. Used Tesla Model S/X modules**       | 22.8 V nom, 232 Ah, 5.3 kWh, 55 lb (25 kg), 26.2 × 11.9 × 3.1 in; 500 A, 750 A for 10 s; 18650 NCA | $1,300 EV West (1-yr warranty, in stock); $690 AmpRevolt reclaimed | Orion BMS 2 and SimpBMS support. ~212 Wh/kg at module level. Coolant channels; cooling need not yet checked |
| B. Used Nissan Leaf gen-1 modules         | 7.6 V, ~0.5 kWh, LMO, passive cooling only                                                         | ~$38–54 each _(snippet)_; "$67/kWh" tested lot _(snippet)_         | Orion support. Mass not captured. Sellers report modules sagging under load                                 |
| C. Used Chevy Volt (LG) sections          | 18s 64.8 V, 10.69 kWh section, LG 60 Ah cells _(snippet)_                                          | Not found                                                          | PHEV cells, likely power-capable, but no verified discharge rating or BMS statement                         |
| D. New LFP prismatic (EVE LF280K, 100 Ah) | 3.2 V, 280 Ah (or 100 Ah); ~1C continuous, ~3C pulse                                               | LF280K ~$75–125/cell _(snippet)_; 100 Ah ~$80–125                  | Safest chemistry, long life, bolted busbars                                                                 |
| E. New 21700 power cells (Molicel P45B)   | 3.6 V, 4.5 Ah, ~45–50 A each                                                                       | ~$5–12/cell _(snippet; often sold out)_                            | What FSAE teams use. Spot-welded custom pack                                                                |
| F. Samsung SDI ESS pack (EV West, new)    | 87 V, 19.5 kWh, 2P24S, 120 Ah cells                                                                | $2,299, in stock                                                   | Stationary-storage cells: discharge rating, chemistry and mass not listed                                   |

## Pack configurations (my arithmetic)

| Config                           | Nominal V | Energy   | Run time   | Modules/cells mass    | Peak / continuous (from ratings)        | Parts cost                              |
| -------------------------------- | --------- | -------- | ---------- | --------------------- | --------------------------------------- | --------------------------------------- |
| **A: 4 Tesla modules in series** | ~91 V     | 21.2 kWh | **60 min** | ~100 kg               | ~60 kW for 10 s; ~40 kW at 500 A        | $2,760–5,200                            |
| A: 5 Tesla modules in series     | ~114 V    | 26.5 kWh | > 60 min   | ~125 kg               | ~75 kW for 10 s                         | $3,450–6,500                            |
| B: 20 Leaf gen-1 in series       | ~152 V    | 10 kWh   | 30 min     | not known             | ~30 kW at a ~3C limit: **too weak**     | ~$800–1,100                             |
| D: 40 × 100 Ah LFP in series     | ~128 V    | 12.8 kWh | 30+ min    | not known             | ~13 kW continuous at 1C: **too weak**   | ~$3,200–5,000                           |
| E: 36s17p P45B                   | ~130 V    | ~9.9 kWh | ~30 min    | cells ~45 kg _(est.)_ | far above need (17 × ~45 A)             | ~$3,100–7,300 + welder, nickel, holders |
| F: Samsung ESS pack              | 87 V      | 19.5 kWh | ~60 min    | not listed            | unknown; ESS cells are usually low-rate | $2,299                                  |

## Reading the table

- **A (Tesla modules) is the best fit for principle 5.** Four bolt-together modules, sold in stock
  with a warranty, BMS-supported, and the best energy density of the salvage options. Because each
  module is 5.3 kWh, the smallest useful pack is ~21 kWh, which **meets the 60-min goal**, at about
  100 kg of modules. Catch: ~91 V nominal (~79 V empty) is at the bottom of the ~100–150 V
  conversion-motor range, so the motor/controller (D2) must accept it, or go to 5 modules.
- **E (21700 custom pack) is lightest** and is what FSAE teams build, but it is the least
  maintainable: hundreds of spot-welded cells, no swapping a bad cell, and the most build risk. It
  only makes sense if 30 min and minimum mass win over maintainability.
- **B, D: not enough power at a ~10 kWh size.** They would need to be oversized (heavier) to deliver
  50+ kW.
- **C, F: promising but unverified.** Volt sections have no price or rating found; the ESS pack is
  cheap but its discharge rating must come from EV West before it is considered.

## Rules and safety notes

- **FSAE segment limit:** < 120 V DC and ≤ 6 MJ (~1.67 kWh) per segment (EV.5.1.2 in recent
  rulebooks; the 2026 text was not readable, verify). A Tesla module is ~21 MJ, so option A **does
  not meet the segment-energy rule**; it matters only if D4 says follow the rules strictly. The rule
  exists to limit the energy a builder handles at once; each Tesla module is low voltage (≤ 25 V)
  but high energy, so handling procedures still apply.
- **Used modules need load testing,** not just voltage checks: a module with high internal
  resistance can sag dangerously under load.
- **Chevy Bolt modules:** check recall status (LG cell defects) before buying any.

## Recommendation

**Option A: 4 used Tesla Model S modules (~91 V, ~21 kWh)**, bought from a vendor that load-tests
and warranties them, with an Orion BMS 2. It meets the 60-minute goal for roughly $2,800–5,200, and
every part is replaceable. Confirm in the motor/controller comparison that a ~80–100 V system gives
enough power; if not, 5 modules (~114 V). Fallback if mass proves too high: option E at ~10 kWh.

## Sources

- [EV West: Tesla Model S module](https://evwest.com/tesla-model-s-lithium-ion-battery-18650-ev-module-22-8-volt-5-3-kwh)
- [EV West: batteries](https://evwest.com/batteries)
- [EV West: Samsung SDI ESS 19.5 kWh](https://evwest.com/ess-19-5-samsung-sdi-ess-energy-storage-battery-24s-87-volt-new-19-5kwh-arranged-2p24s-with-the-new-samsung-120ah-sdi-cells)
- [Fuel2Electric: AmpRevolt Tesla module](https://www.fuel2electric.com/amprevolt/tesla-model-s-5-3kwh-battery-module-reclaimed-)
- [Orion BMS: Tesla modules](https://www.orionbms.com/manuals/pdf/tesla_modules.pdf)
- [Orion BMS: Nissan Leaf modules](https://www.orionbms.com/manuals/pdf/nissan_leaf_modules.pdf)
- [Greentec: Leaf modules](https://www.greentecauto.com/hybrid-battery/nissan/48-gen-1-nissan-leaf-battery-modules)
- [Battery Hookup: LG Chem 18s Volt section](https://batteryhookup.com/products/lg-chem-18s-64-8v-180ah-10-69kwh)
- [18650batterystore: EVE LF280K](https://www.18650batterystore.com/products/eve-lf280k)
- [Batteryspace: 100 Ah LFP](https://www.batteryspace.com/lifemnpo4-prismatic-module-3-2v-100ah-3c-rate-320wh---un38-3-passed.aspx)
- [Battery Junction: Molicel P45B](https://www.batteryjunction.com/products/molicel-inr21700-p45b)
- [FSAE EV.5.1 annotated](https://sites.google.com/unca.edu/electrical/annotated-rules/ev-5-energy-storage/ev-5-1-accumulator)
- [Load testing used cells (arXiv 2026)](https://arxiv.org/html/2603.29107v2)
- [GM Bolt module recall](https://techcrunch.com/2021/09/20/gm-to-replace-battery-modules-in-recalled-chevy-bolt-evs-starting-next-month)

## Chevrolet Volt gen 2 pack (research 2026-12-11, for D22)

Chosen by George on 2026-12-11 for the single-seat racer. Two web passes the same day; vendor and
NHTSA/INL PDFs were mostly unreadable, so several figures are secondary. "Est." marks my estimates.

| Item                               | Value                                                                                                                                                                                                                                              | Source                                                                                                                                                                                                                                   |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Energy                             | 18.4 kWh total, 14 kWh usable (GM's window)                                                                                                                                                                                                        | [Wikipedia](<https://en.wikipedia.org/wiki/Chevrolet_Volt_(second_generation)>)                                                                                                                                                          |
| Cells                              | 192 LG Chem, 26 Ah, two in parallel, 96 in series (52 Ah)                                                                                                                                                                                          | [Charged EVs, 2015](https://chargedevs.com/features/2016-chevy-volt-gms-top-electrification-engineers-on-designing-the-all-new-erev/)                                                                                                    |
| Nominal voltage                    | ~355 V (sources say 337-360 V); 395 V peak                                                                                                                                                                                                         | InsideEVs; theweeklydriver; Amped Auto (secondary)                                                                                                                                                                                       |
| Mass                               | 183 kg with case                                                                                                                                                                                                                                   | [TU Delft](https://ocw.tudelft.nl/course-readings/2-4-3-volt-gen-2-phev/)                                                                                                                                                                |
| Shape                              | ~1.6 m T (63 in tunnel, 35.4 in rear T, 11.8 in high); probably 3 sections, cell split per section not found                                                                                                                                       | CleanTechnica; InsideEVs video chapters; Amped (generation unclear)                                                                                                                                                                      |
| Power                              | ~120 kW pack power (GM engineers); 430 A peak at 395 V (secondary); INL measured 131 kW peak, 29 kW regen (seen only in a summary)                                                                                                                 | Charged EVs; Amped Auto; INL fact sheet (403)                                                                                                                                                                                            |
| Continuous rating, C-rate, cell IR | Not found                                                                                                                                                                                                                                          |                                                                                                                                                                                                                                          |
| Cooling                            | Liquid plate against every cell, foam compression pads, heater, external chiller; coolant spec and flow not found                                                                                                                                  | Charged EVs; VehicleServicePros                                                                                                                                                                                                          |
| BMS                                | GM BECM on the pack (balancing, contactors); known failures, NHTSA PE23022, 15-yr coverage extension for 2016-18. OVMS reads 96 cell voltages and SOH over the car's CAN. No public decode of the internal bus; no Orion/SimpBMS gen 2 build found | iATN; theweeklydriver; [OVMS docs](https://docs.openvehicles.com/en/latest/components/vehicle_voltampera/docs/index.html)                                                                                                                |
| Prior use with a Tesla drive unit  | S2000 drag car, two gen 2 packs + Model S rear drive unit ("could handle the high current requests of drag racing"); FF 818 kit car (Volt generation not stated)                                                                                   | [Jalopnik 2019](https://jalopnik.com/an-electric-swapped-honda-s2000-is-delicious-blasphemy-1831441635); [Electrek 2016](https://electrek.co/2016/10/03/all-electric-kit-car-with-tesla-drivetrain-runs-a-quarter-mile-in-10-1-seconds/) |
| Price                              | Used: $1,000-3,000 eBay asking prices (unconfirmed, no sold data); reman $7,999 (Greentec, 2026)                                                                                                                                                   | eBay snippets; [Greentec](https://www.greentecauto.com/product-category/chevrolet/volt/volt-2016-2019)                                                                                                                                   |
| BMS cost if replaced               | Orion BMS 2, 96 cell: $1,225 MSRP; Greentec 108-cell kit with contactors: $470                                                                                                                                                                     | [Orion](https://www.orionbms.com/products/orion-bms-standard/); [Greentec](https://www.greentecauto.com/?p=155221)                                                                                                                       |

**Fit for this car (est.):** track lapping averages ~15 kW (§7.1 of the spec), well inside ~120 kW;
peaks are the limit, so cap the drive unit near 120 kW in the controller. 14-18 kWh covers a
30-minute session with margin.

**Open risks:** (1) no continuous power rating; log pack temperatures on the first test day. (2)
BMS: decode GM's BECM (the S2000 team did, code unpublished) or replace it with an Orion; and
whether the sections separate cleanly for re-boxing. (3) Used-pack health: buy from a salvage car
that can still be read over OBD (per-cell voltages, SOH via OVMS-style CAN reads).

**Compared (2026-12-11):** 16 Tesla modules 400 kg, $11,000 reclaimed / $20,800 new old stock; Prius
Prime gen 1 8.8 kWh, 95s, 120-130 kg, no used price found; Prius Prime 2023+ probably 72s
(unverified), not 400 V; RAV4 Prime 18.1 kWh, 96s, mass and used price not found; new Molicel P45B
96s6p ~9.3 kWh, ~60 kg pack (est.), ~$4,000-5,200 in cells.
