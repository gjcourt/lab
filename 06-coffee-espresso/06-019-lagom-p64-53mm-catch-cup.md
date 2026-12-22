---
title: 'Lagom P64 Catch Cup for 53mm Workflow'
number: '06-019'
category: 'coffee-espresso'
difficulty: 'Easy'
time_commitment: '1-2 days'
target_skills: 'Parametric CAD (Onshape), 3D printing or machining, dimensional fit'
status: 'Not Started'
depends_on:
  - hardware/lagom-p64
---

# Lagom P64 Catch Cup for 53mm Workflow

## Description

Design a replacement catch cup for the **Option-O Lagom P64** grinder sized to the **53 mm**
portafilter workflow rather than the stock cup.

The 53 mm figure is not arbitrary: the **La Spaziale Mini Vivaldi II / Lucca A53 Mini** takes a **53
mm** portafilter, while the **Cafelat Robot** is **58 mm**. Two basket standards in one kitchen
means the stock catch cup matches neither dosing workflow cleanly.

## CAD

**Onshape:**
<https://cad.onshape.com/documents/934825dc483925d28bc9729c/w/172d3ef7f3a4919f6b20b8d6/e/42581aab5c654eaf2b1c7f47>

## Open questions

- **Fit reference** — is the cup sized to the 53 mm _basket_, to a 53 mm dosing cup, or to the P64's
  own chute/magnet interface? All three are different constraining dimensions.
- **Retention** — the P64's stock cup locates magnetically. Does the replacement reuse that, or
  friction-fit?
- **Material and process** — 3D printed (PLA/PETG food-contact caveats) or turned from
  aluminium/stainless? Printed is faster to iterate; metal is what the rest of the setup is.
- **Static** — grounds cling. Does the geometry need an RDT workflow assumption or an anti-static
  treatment?

## Exit Criteria

- [ ] Constraining dimension identified and measured (basket / dosing cup / chute)
- [ ] Parametric Onshape model with the fit dimension as a driving parameter
- [ ] One physical iteration produced and test-fitted
- [ ] Retention method proven (magnet or friction)
- [ ] Grounds transfer cleanly with no measurable retention penalty vs stock

## Progress

- [x] Onshape document created (empty — no geometry yet)
- [x] Fit reference confirmed: the **basket**. The cup's 2.2mm lip drops into the basket; stock lip
      is 57.9mm for 58mm baskets. Stock cup measured 2026-12-05; basket top ID measured 53.8,
      designed to the 53.3 standard.
- [x] Parametric model: [`_reference/catch-cup/`](_reference/catch-cup/README.md) (CadQuery, exports
      STEP for Onshape + STL). Lip 52.7mm; body and flange unchanged from stock.
- [x] ~~Test rings~~ skipped (George, 2026-12-05): order the cup directly with the lip at 52.7 (fits
      a 53.3 bore). JLC3DP quote 2026-12-05: MJF PA12-HP dyed black $19.86 + $3.30 shipping.
- [x] First iteration produced and fit-tested: the printed cup seats correctly and the 52.7 lip fits
      the basket. **Retention flaw found (2026-12-22):** grounds cling to the shoulder when the cup
      is inverted to dump. Cause is geometric, not just static — the stock-style shoulder is a
      convex spline that flattens to ~35° from horizontal near the neck, leaving a shallow,
      near-horizontal band that grounds rest on. (Print roughness and static add to it but aren't
      the mechanism.)
- [x] Shoulder redesigned to a **straight 60° cone** (2026-12-22):
      [`_reference/catch-cup/`](_reference/catch-cup/README.md), driving parameter `SHOULDER_ANGLE`
      (default 60° from horizontal), small 1.5mm knee fillet. Cone top anchored at the existing
      neck, so **overall height stays 66.1mm**; the cone base lands at z≈46.5 (above the flange top
      at z≈39.8), and an assertion fails if a steeper angle would reach the flange (max ~67°). Body,
      flange, floor and neck unchanged. Cost: catch volume 213.7→204.3cm³ (~9cm³). Before/after
      cross-section in [`out/cross-section.png`](_reference/catch-cup/out/cross-section.png).
- [ ] Reprint the 60° cone and re-run the dump test (dose, invert, tap N×, weigh residue) against
      the first cup — the open retention check. 60° is the shallow end of the mass-flow range; it
      can be steepened (bump `SHOULDER_ANGLE`) up to ~67° before the cone base reaches the flange,
      with no change to height or how the cup seats.

## References

- Espresso profiling context: [`06-001`](06-001-lucca-a53-mini-leva-firmware-integration.md)
