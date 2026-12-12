# Final drive and differential

Research from 2026-12-05 for [design-spec.md](design-spec.md) §6. Prices are retailer listings seen
that day, not quotes. Inputs: Motenergy ME1616 (134 Nm peak, 8000 rpm max; see
[motor-options.md](motor-options.md)), 13" wheels with a 20.5×7 tire (521 mm OD, 1.637 m
circumference), target ~6:1 for ~130 km/h.

## Reduction: one #520 chain stage, diff raised slightly

8000 rpm ÷ 6 on a 1.637 m tire is ~131 km/h, which matches the target. The question is whether 6:1
fits in a single chain stage without the rear sprocket hitting the ground.

Sprocket pitch diameter = pitch ÷ sin(180°/N). Our arithmetic, not sourced:

| Chain | Sprockets | Ratio | Rear sprocket diameter | Ground clearance, diff at hub height | Chain pull at 134 Nm |
| ----- | --------- | ----- | ---------------------- | ------------------------------------ | -------------------- |
| #520  | 13 : 78   | 6.0   | ~394 mm                | ~63 mm (too low)                     | ~4.1 kN              |
| #520  | 12 : 72   | 6.0   | ~364 mm                | ~78 mm                               | ~4.4 kN              |
| #428  | 13 : 78   | 6.0   | ~316 mm                | ~102 mm                              | ~5.1 kN              |

- **Raising the diff ~40 mm above the hub centre** (common; tripod joints take the small axle angle)
  puts the #520 12:72 sprocket ~120 mm off the ground.
- **#520 over #428:** #520 has roughly twice the breaking strength, and a small front sprocket at
  high rpm is a high-wear case. #428 packages better but runs closer to its limit.
- **Two stages** (a countershaft) are the fallback if the sprocket can't be packaged. The FSAE
  examples found all run lower ratios on one stage, eg NAU 2025 at 11:42 (3.8:1) on #520
  ([report](https://sce.nau.edu/capstone/projects/ME/2025/F24toSp25_Formula25/documents/FSAE_PowertrainReport1.docx)),
  so 6:1 in one stage is not a proven layout here.
- Not researched: belt drive (Gates Poly Chain or Carbon) and gearboxes.

## Differential

At the diff: 134 Nm × 6 ≈ 800 Nm static, plus shock loads.

| Option                                  | Price                 | Weight           | Notes                                                                                 |
| --------------------------------------- | --------------------- | ---------------- | ------------------------------------------------------------------------------------- |
| **Taylor Race MK4** (Quaife ATB, chain) | $3,050                | Not seen         | Current FSAE model; two sprocket bolt patterns. Torque rating and stock not confirmed |
| Taylor Race MK3 (Quaife ATB, chain)     | $3,475                | ~3.2–3.7 kg      | **1220 Nm stated capacity**                                                           |
| Taylor Race MK2 / Classic               | $2,875 / $2,725       | ~4 kg (MK2)      | Rebuild service $299                                                                  |
| Drexler FSAE V1/V2/V3 (clutch LSD)      | $4,156                | 2.4 kg + adapter | 120/140/160 mm bearing spacing; no torque rating listed                               |
| Torsen University Special               | —                     | —                | No longer sold to teams ([Torsen](https://torsen.com/?p=15))                          |
| Spool (solid axle)                      | ~a few hundred (est.) | Light            | No current listing found; simple machined part                                        |
| Salvaged ATV diff                       | —                     | —                | Not researched                                                                        |

**Spool vs LSD.** Old fsae.com threads (read through search summaries, not opened) split: "Run a
spool. Incredibly easy to make, super cheap, and almost unbreakable" vs a spool making the car "a
dog" if the setup doesn't suit it
([fsae.com](https://www.fsae.com/forums/archive/index.php/t-407.html)). The single-motor chain-drive
theses found used an LSD
([MIT](https://dspace.mit.edu/bitstream/handle/1721.1/112533/1012940134-MIT.pdf?sequence=1)).

**Recommendation: Taylor Race MK4 (or MK3 for its published 1220 Nm rating).** A Quaife ATB is a
gear-type LSD with no clutch packs to wear or adjust, and Taylor rebuilds it for $299, which fits
the maintenance principle. A spool is the budget fallback, at the cost of more understeer and tire
scrub on tight autocross courses.

## Axles

| Option                                   | Price          | Notes                                                             |
| ---------------------------------------- | -------------- | ----------------------------------------------------------------- |
| RCV FSAE axle shaft (11/13/15")          | $260–286 each  | Pairs with RCV hubs in [uprights-options.md](uprights-options.md) |
| RCV lightened tripod                     | $105 each      | Undated brochure                                                  |
| Taylor FSAE tripod (18T Lightning)       | Not seen       | Matches Taylor diff housings                                      |
| Polaris RZR rear axle (Moose, All Balls) | ~$100–245 each | Spline and length fit to the diff not verified                    |

**Recommendation:** a matched set: Taylor tripods for the diff side and RCV axles to the RCV hubs.
RZR axles are the budget option once spline fit is checked.

## Package

| Item                           | Recommended        | Budget fallback       |
| ------------------------------ | ------------------ | --------------------- |
| Differential                   | Taylor MK4, $3,050 | Spool, ~$300–500 est. |
| #520 chain + 12T/72T sprockets | ~$200 est.         | ~$200 est.            |
| Axles + tripods (pair)         | ~$800              | RZR axles, ~$300      |
| Diff carriers / motor mount    | Fabricated (frame) | Same                  |
| **Total**                      | **~$4,000–4,500**  | **~$800–1,000**       |

## Next steps

- Taylor Race: MK4 torque rating, stock and lead time, 520 sprocket and tripod prices.
- Model the 12:72 sprocket and raised diff in [proto-chassis](proto-chassis/) to confirm ground
  clearance and the motor's chain line.
- Check chain-speed and wear limits for a 12T #520 sprocket at 8000 rpm (~25 m/s).

## Sources

- [Taylor Race MK4 diff](https://www.taylor-race.com/products/mk4-tre-quaife-atb-chain-drive-differential-for-fsae-and-firman-rfr-f1000)
- [Taylor Race MK3 diff](https://www.taylor-race.com/products/mk3-tre-quaife-atb-chain-drive-differential-for-fsae)
- [Taylor Race MK2 diff](https://www.taylor-race.com/products/mk2-tre-quaife-atb-chain-drive-single-center-drive-no-sprocket-adapter)
- [Taylor Race differentials](https://www.taylor-race.com/collections/differentials) and
  [FSAE collection](https://www.taylor-race.com/collections/fsae)
- [Autotech: Drexler FSAE differential](https://autotech.com/i-30499381-drexler-fsae-differential-v1-v2-v3.html)
- [Torsen FSAE page](https://torsen.com/?p=15)
- [RCV Performance FSAE brochure](https://cdn.shopify.com/s/files/1/0368/1989/files/FSAE_Brochure.pdf)
- [JP Cycles: Moose RZR rear axle](https://www.jpcycles.com/product/moose-racing-oem-rear-axle-polaris-rzr-2010-2014)
- [NAU 2025 FSAE powertrain report](https://sce.nau.edu/capstone/projects/ME/2025/F24toSp25_Formula25/documents/FSAE_PowertrainReport1.docx)
- [MIT thesis: single-motor FSAE drivetrain](https://dspace.mit.edu/bitstream/handle/1721.1/112533/1012940134-MIT.pdf?sequence=1)
- [fsae.com: spool vs differential thread](https://www.fsae.com/forums/archive/index.php/t-407.html)
- [fsae.com: single-motor EV thread](https://fsae.com/forums/archive/index.php/t-6652.html)
