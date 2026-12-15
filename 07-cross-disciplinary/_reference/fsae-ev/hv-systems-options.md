# BMS, shutdown circuit, charging, LV power and cooling

> **2026-12-06, road car: the pack is now 10 Tesla modules in series, ~228 V nominal (~200–250 V),
> with a Tesla Model S small drive unit (design-spec D2, D14).** Parts below were chosen for ~91 V;
> what changes:
>
> | Part                  | ~91 V choice below                            | At ~228 V                                                                                                          |
> | --------------------- | --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
> | BMS                   | Orion BMS 2, 24-cell                          | 60 cells in series: needs a larger Orion 2 (72-cell size); check Tesla-module wiring for 10 modules                |
> | Charger               | Elcon/TC 6.6 kW, 96 V                         | A 6.6 kW CAN unit whose output covers ~200–255 V                                                                   |
> | DC-DC                 | Mean Well SD-500H-12 (72–144 V in)            | Needs ~180–270 V input; not chosen yet                                                                             |
> | Precharge             | Sevcon internal                               | The drive unit's inverter needs an external precharge circuit (resistor + relay)                                   |
> | Contactors, fuse, IMD | EV200 (900 V), FWH-600A (500 V), Bender IR155 | Voltage ratings still fit; re-size the fuse for the drive unit's current                                           |
> | DC fast charging      | n/a                                           | ~228 V clears public chargers' ~150–200 V minimum; a CCS controller (Foccci) can come later (road-car-research.md) |
>
> **Picks at ~228 V (research 2026-12-06; prices are single listings, PDFs unread):**
>
> | Part               | Pick                                                                                                                               | Price                                                                                              | Why / caveat                                                                                                                                                  |
> | ------------------ | ---------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
> | BMS                | Orion BMS 2, 60-cell                                                                                                               | $1,020 MSRP + harnesses, current sensor ([Orion](https://www.orionbms.com/?p=599))                 | Orion documents Model S modules (6 cells each; remove the Tesla monitor boards, keep the harnesses)                                                           |
> | Charger            | Elcon/TC HK-LF-216-28, 6.6 kW, 70–290 V                                                                                            | ~$729 listed in stock ([EVcomponents](https://evcomponents.com/elcon-tc-hk-lf-6600w-charger.html)) | Covers 198–252 V; Orion controls Elcon over CAN natively; add an analog shut-off as Orion recommends                                                          |
> | DC-DC              | Brusa BSC546-B12 (150–800 V in)                                                                                                    | ~$930, one eBay seller (snippet)                                                                   | Common 220–450 V units (EVPT, Elcon 1.5 kW, ~€390–$425) stop below ~215 V, the bottom ~15% of the pack; usable only if the BMS ends discharge there           |
> | Drive-unit control | **A:** AEM SDU board ($1,079 at JEGS, ships 12/08/2026) + AEM VCU200 (price not found). **B:** openinverter front-drive-unit board | A: ~$1,100 + VCU                                                                                   | A: commercial, supported; the VCU200 sequences contactors and drives precharge. B: open source, cheaper, drives the precharge relay and main contactor itself |
> | Precharge          | Resistor + relay, driven by the VCU (A) or board (B)                                                                               | —                                                                                                  | Size once the inverter's DC-link capacitance is known (not found)                                                                                             |

Research from 2026-12-05 for [design-spec.md](design-spec.md) §7–8. Prices come from search-result
summaries, not opened pages; treat all as indicative. Inputs: 4 Tesla Model S modules in series
(24S, ~91 V nominal, charged to 96 V, ~21 kWh; [battery-options.md](battery-options.md)), Sevcon
Gen4 Size 6 and ME1616 ([motor-options.md](motor-options.md)). _est._ marks our own arithmetic.

## BMS

| Option                   | Price                          | How it connects to the Tesla modules                                                                                                                                   |
| ------------------------ | ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Orion BMS 2, 24-cell** | $820 MSRP ($968 at a reseller) | Wire to each module's per-cell reference taps and thermistors; ignores the Tesla boards ([Orion Tesla manual](https://www.orionbms.com/manuals/pdf/tesla_modules.pdf)) |
| SimpBMS                  | Not found                      | Reads the stock Tesla module boards over their daisy-chain                                                                                                             |

**Recommendation: Orion BMS 2 (24-cell).** It sends charge and discharge current limits over CAN
([Orion](https://www.orionbms.com/?p=108)), the Sevcon Gen4 has a "battery current limit controlled
by compatible BMS" mode
([Sevcon manual](https://www.manualslib.com/manual/1546040/Sevcon-Gen4.html?page=109)), and Orion
controls Elcon chargers natively. It is the most-documented route. Open item: no Orion→Sevcon
message mapping was found; expect to configure it by hand.

## Shutdown circuit

| Item                               | Pick                                 | Price seen     | Notes                                                                        |
| ---------------------------------- | ------------------------------------ | -------------- | ---------------------------------------------------------------------------- |
| Insulation monitor (IMD)           | Bender IR155-3204                    | Quote only     | The standard FSAE part                                                       |
| Isolation contactors (×2, + and −) | TE Kilovac EV200 (500 A, 900 V)      | ~$220–260 each | Budget: Gigavac GV200PA-1, ~$156. GX14 (350 A) is too small                  |
| Main fuse                          | Bussmann FWH-600A (500 V)            | ~$310–454      | Check its time-current curve against the 550 A Sevcon peak                   |
| Precharge                          | **Sevcon internal**                  | $0             | Manual: no external inrush limiting needed if Gen4 drives the line contactor |
| Service disconnect, BSPD, TSAL     | Build (BSPD/TSAL are small circuits) | Not priced     | Teams build BSPDs ([example](https://github.com/aditeyadc/bspd))             |

## Charger

| Option                                     | Price                      | Charge time for ~21 kWh _(est.)_ |
| ------------------------------------------ | -------------------------- | -------------------------------- |
| Elcon/TC HK-J 3.3 kW, 96 V (34–132 V), CAN | ~€650 (out of stock, EU)   | ~7 h                             |
| Elcon/TC HK-J 6.6 kW, 96 V, CAN            | ~€1,190 EU; from $1,820 US | ~3.5 h                           |

**Recommendation: offboard Elcon/TC with the CAN option, 96 V range.** Orion has built-in Elcon
support, and the charger stops if CAN goes quiet for 5 s
([Orion](https://www.orionbms.com/charger-integration/interfacing-elcon/)). 3.3 kW runs on a 120 V
or 240 V circuit and charges overnight; 6.6 kW needs a 240 V / 40 A circuit and allows a mid-day
recharge at the track.

**Decided 2026-12-06: 6.6 kW, charging on 240 V** (George). At 240 V it draws ~28–30 A, so it wants
a 40 A circuit (continuous load ≤ 80% of the breaker). On a 30 A circuit, have the Orion cap the
charge current to ~24 A input (~5.5 kW, ~4 h).

## LV power

- **DC-DC: Mean Well SD-500H-12** (72–144 V in, 500 W), ~£133. Preferred over the Elcon 48–96 V unit
  ($260) because the Elcon's input tops out at the pack's 96 V full charge, leaving no margin.
- **12 V battery:** small LiFePO4 (eg 10–20 Ah); not priced.

## Cooling

- **ME1616:** 4–10 L/min coolant flow per Thunderstruck
  ([page](https://www.thunderstruck-ev.com/me1616.html)); no official Motenergy datasheet found.
- **Heat load _(est.)_:** ~88% motor + controller efficiency at ~15 kW average → ~2 kW to reject,
  peaking higher on long straights.
- **Pump:** Davies Craig EBP40 (~35 L/min), ~$245 for the 24 V US version; check 12 V availability.
- **Radiator and fan:** a motorcycle-size radiator (eg from a 600 cc sportbike) with a 12 V fan; not
  priced.

## Package

| Item                                | Price                    |
| ----------------------------------- | ------------------------ |
| Orion BMS 2 (24-cell)               | ~$820–970                |
| Bender IR155 IMD                    | Quote (_est._ ~$300–500) |
| 2 × Kilovac EV200                   | ~$480                    |
| Main fuse + holder                  | ~$350–500                |
| Charger, 6.6 kW                     | ~$1,300–1,800            |
| DC-DC + 12 V LiFePO4                | ~$300 (_est._)           |
| Pump, radiator, fan, hoses          | ~$500–700 (_est._)       |
| BSPD, TSAL, MSD, wiring, connectors | ~$500–1,000 (_est._)     |
| **Total**                           | **~$4,000–6,300**        |

## Next steps

- Quote: Bender IR155-3204 (US distributor), Elcon 96 V CAN charger in US stock.
- Confirm a 12 V coil option for the EV200 and the FWH-600A curve at 550 A.
- Map Orion's CAN current-limit messages to the Sevcon's BMS-limit objects.
- Confirm the 240 V circuit's breaker size (40 A for full 6.6 kW).

## Sources

- [Orion BMS 2](https://www.orionbms.com/?p=11),
  [specifications](https://www.orionbms.com/downloads/documents/orionbms2_specifications.pdf),
  [Tesla module manual](https://www.orionbms.com/manuals/pdf/tesla_modules.pdf),
  [current limits](https://www.orionbms.com/?p=108),
  [Elcon integration](https://www.orionbms.com/charger-integration/interfacing-elcon/)
- [EVShop: SimpBMS](https://evshop.eu/en/bms/280-simp-bms-battery-management-system.html)
- [Sevcon Gen4 manual (ManualsLib)](https://www.manualslib.com/manual/1546040/Sevcon-Gen4.html)
- [Bender IR155-3204](https://www.bender.de/en/products/insulation-monitoring/isometer-ir155-3203-ir155-3204/)
- [DigiKey: TE Kilovac EV200](https://www.digikey.sg/en/product-highlight/t/te-connectivity-aerospace-defense-and-marine/kilovac-lightweight-dc-contactors),
  [Gigavac GV200PA-1](https://www.digikey.com.br/en/products/detail/sensata-gigavac-clean-energy/GV200PA-1/17867417)
- [Standard Electric: Bussmann FWH-600A](https://www.standardelectricsupply.com/Bussmann-FWH-600A-High-Speed-Fuse)
- [EVShop: TC charger 3.3 kW 96 V CAN](https://evshop.eu/en/home/222-tc-charger-33kw-can-96v-34-132v-32a.html),
  [6.6 kW](https://evshop.eu/en/chargers/226-tc-charger-66kw-can-96v-34-132v-64a.html),
  [Electric Motorsport chargers](https://www.electricmotorsport.com/ev-parts/chargers?cat=128)
- [Electric Motorsport: Elcon DC-DC](https://electricmotorsport.com/elcon-48-96v-to-12v-500w-dc-dc-converters.html),
  [RS: Mean Well SD-500H-12](https://uk.rs-online.com/web/p/dc-dc-converters/6783666)
- [Thunderstruck: ME1616](https://www.thunderstruck-ev.com/me1616.html)
- [Davies Craig pumps](https://daviescraig.com.au/electric-booster-pumps),
  [American Muscle: EBP40 24 V](https://www.americanmuscle.com/challenger-ebp40-electric-booster-pump-24-volt-dc-9041.html)
- [GitHub: BSPD example](https://github.com/aditeyadc/bspd)
