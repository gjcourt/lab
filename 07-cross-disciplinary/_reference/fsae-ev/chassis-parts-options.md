# Brakes, dampers, steering, pedals and harness

Research from 2026-12-05 for [design-spec.md](design-spec.md) §5. Prices are retail listings seen in
search results that day; vendor pages were mostly not opened, so confirm each before ordering. Items
marked _est._ are our estimates, not sourced.

## Brakes

FSAE asks for two independent hydraulic circuits and a brake-overtravel switch.

| Item                     | Recommended                                                     | Budget                                                |
| ------------------------ | --------------------------------------------------------------- | ----------------------------------------------------- |
| Calipers (×4)            | **Wilwood GP200**, 1.25" pistons, 0.25" disc: ~$159 each, ~$635 | Wilwood PS-1 (120-8373, 0.19" disc): ~$98 each, ~$400 |
| Rotors (×4)              | Not found; size to fit inside the 13" wheel and caliper         | —                                                     |
| Master cylinders (×2)    | Two Wilwood compact remote MCs, _est._ ~$70–90 each             | —                                                     |
| Pedal + balance bar      | **Wilwood 340-15078** with Tru-Bar balance bar: ~$400           | Wilwood 340-17698 floor-mount: ~$177                  |
| Pressure sensor          | AiM 0–2000 psi: $159                                            | Lowdoller 899-series 0–1500 psi: ~$64                 |
| Lines, overtravel switch | Not priced                                                      | —                                                     |

- The rotor has to match the caliper's disc thickness (GP200 0.25", PS-1 0.19").
- **Regen:** no source found on sizing brakes smaller because of regen. Size the friction brakes to
  stop the car on their own; regen is a bonus and can fail or be limited by a full battery.

## Dampers and springs

| Option                              | Price                                       | Notes                                                                            |
| ----------------------------------- | ------------------------------------------- | -------------------------------------------------------------------------------- |
| **Öhlins TTX25 MkII FSAE** (200/57) | **$2,860 for four** (Essex Parts)           | The usual FSAE damper. Rebuild and revalve kits sold. Listed "not ready to ship" |
| Cane Creek DB Kitsuma Coil          | ~$730 each + spring, ~$3,100–3,300 for four | Retail; an older G1 seen at $330–450 but possibly stale or sold out              |
| Fox DHX (revalved)                  | No current price                            | Called cheap and effective in a 2008 forum post                                  |

**Recommendation: Öhlins TTX25 FSAE.** At current listings it is not more expensive than the
mountain-bike alternative, it is built for this car class, and rebuild kits exist. Coil over air: a
UT team guide says coil is better on small bumps and traction, air is lighter and more tunable
([UT wiki](https://utexas.atlassian.net/wiki/spaces/LHRSOLAR/pages/262078912/Shock+Selection)).

## Steering

| Item                    | Recommended                          | Alternatives                                |
| ----------------------- | ------------------------------------ | ------------------------------------------- |
| Rack                    | **Kaz Technologies FSAE rack: $850** | Formula Seven €1,490 ex VAT; Pegasus $1,959 |
| Quick-release hub       | Strange Q1200: ~$123                 | Allstar 3/4" SFI 42.1 kit: ~$68             |
| Column, U-joints, wheel | Not priced                           | —                                           |

Check the quick-release hub against the FSAE rule before buying; not verified.

## Pedal box and sensors

- No off-the-shelf pedal assembly found with a stated **~100 mm slide**. The usual answer is to
  mount the pedal assembly on a plate that bolts to the floor rails at several positions (a
  fabricated part), or a fixed pedal box with an adjustable seat back. This is a design item, not a
  purchase.
- **Throttle (APPS):** two sensors required; not priced.

## Seat and harness

- **Harness:** Simpson 5-point latch-and-link (29063BKH), ~$145–170 (backordered); other SFI 16.1
  5-point harnesses ~$138–154. FSAE rules call for a 6-point harness (or a 5-point with specific
  features). **Check the rule; budget a 6-point.**
- **Seat:** not priced. FSAE cars usually use a foam-molded or composite seat shaped to the driver;
  for a 5'7"–6'2" range, a seat with swappable foam inserts.

## Totals

| Group                                                                                             | Recommended        | Budget      |
| ------------------------------------------------------------------------------------------------- | ------------------ | ----------- |
| Brakes (calipers, MCs, pedal, sensor)                                                             | ~$1,350            | ~$800       |
| Dampers (4)                                                                                       | $2,860             | $2,860      |
| Steering (rack, QR hub)                                                                           | ~$970              | ~$920       |
| Harness                                                                                           | ~$170              | ~$140       |
| **Priced subtotal**                                                                               | **~$5,350**        | **~$4,700** |
| Not yet priced: rotors, lines, overtravel switch, 2nd sensor, APPS, column, U-joints, wheel, seat | _est._ ~$800–1,500 |             |

## Next steps

- Rotors: pick a diameter that clears the GP200 inside the chosen 13" wheel.
- Confirm Öhlins lead time with Essex; Kaz rack ratio and travel against the steering geometry.
- Read the FSAE rule text for the harness and the steering-wheel quick release.
- Design the sliding pedal plate in the proto-chassis model.

## Sources

- [Vivid Racing: Wilwood GP200](https://www.vividracing.com/wilwood-125-pistons-disc-caliper-gp200-824-inlet-p-156043673.html)
- [Wilwood part search: GP200](https://www.wilwood.com/Search/PartNoSearch?q=gp200)
- [FR Sport: Wilwood PS-1 120-8373](https://frsport.com/products/wilwood-120-8373-caliper-ps-1-rh-1-12-pistons-190-disc)
- [JEGS: Wilwood 340-15078 pedal with Tru-Bar](https://www.jegs.com/i/wilwood-950-340-15078-brake-pedal-assembly-with-tru-bar-balance-bar)
- [AiM brake pressure sensor](https://www.aimshop.com/products/aim-brake-pressure-sensor-0-2000-psi)
- [JEGS: Lowdoller 899 pressure sensor](https://www.jegs.com/i/lowdoller-motorsports-457-8991500-8991500-899-series-pressure-sensor-0-1500-psi)
- [Essex Parts: Öhlins TTX25 MkII FSAE](https://www.essexparts.com/ohlins-ttx25-mkii-fsae-damper),
  [rebuild kit](https://www.essexparts.com/rebuild-kit-1-prior-2014-for-ttx25mkii1422)
- [Loam Wolf: Cane Creek Kitsuma Coil review](https://theloamwolf.com/reviews/components/review-cane-creek-db-kitsuma-coil/)
- [UT Solar wiki: shock selection](https://utexas.atlassian.net/wiki/spaces/LHRSOLAR/pages/262078912/Shock+Selection)
- [Kaz Technologies steering rack](https://kaztechnologies.com/steering-rack)
- [Formula Seven FSAE Pro rack](https://www.formula-seven.com/shop-products/formula-sae-pro-steering-rack/)
- [Pegasus steering rack](https://www.pegasusautoracing.com/productdetails.asp?RecID=389)
- [JEGS: Strange quick-release hubs](https://www.jegs.com/vpt/Strange-Engineering/Steering+Wheel+Quick+Release+Hub)
- [Simpson 5-point harness 29063BKH](https://www.simpsonraceproducts.com/products/harnesses/5_point/parts/29063BKH)
