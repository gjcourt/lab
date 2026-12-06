# Aero

Aero pass from 2026-12-06 for [design-spec.md](design-spec.md). The question: how much aero does a
30–60 min track-day EV want, given that downforce buys grip but drag costs run time?

**Evidence is thin.** Most primary sources (team theses, SAE papers) could not be opened, so the
coefficients below are **estimates**, marked _(est.)_. The rules come from the Formula Student 2026
rulebook text (T 8), which was read directly.

## Rules (Formula Student 2026, T 8)

| Rule            | Limit                                                                                                                                                                            |
| --------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| T 8.2.1         | Ahead of the head restraint: below **500 mm**. Ahead of the front axle and outboard of the front tire's inner edge: below **250 mm**. Behind the head restraint: below **1.1 m** |
| T 8.2.2         | Below 500 mm and behind the front axle: no wider than the outside of the tires. Above 500 mm: **inboard of the rear tires' inner edge**                                          |
| T 8.2.3         | No more than **250 mm behind** the rear tires or **700 mm ahead** of the front tires                                                                                             |
| T 8.2.4         | All limits apply with any suspension setting, with or without the driver                                                                                                         |
| T 8.3           | Each device holds **200 N** over 225 cm² with ≤ 10 mm deflection, and **50 N** at any point with ≤ 25 mm                                                                         |
| T 2.1 / fig. 14 | Minimum ground clearance **30 mm**                                                                                                                                               |
| T 2.4           | Edges a pedestrian could touch: ≥ 3 mm radius forward-facing, ≥ 1 mm elsewhere                                                                                                   |

Not an FSAE competitor, so these are a safety and size baseline (spec D4), but staying inside them
keeps the car legal for FSAE-class autocross and avoids the obvious hazards.

## What aero buys and costs

| Package                    | CL·A _(est.)_ | CD·A _(est.)_ | Mass _(est.)_ |
| -------------------------- | ------------- | ------------- | ------------- |
| Bodywork only (nose, pods) | ~0.3 m²       | ~0.8 m²       | ~7 kg         |
| Bodywork + undertray       | ~1.3 m²       | ~0.9 m²       | ~14 kg        |
| Full (front + rear wings)  | ~3.5 m²       | ~1.5 m²       | ~24 kg        |

Data points found: a 208 kg FSAE car made ~400 N of downforce at 80 km/h (CL·A ≈ 1.35 m²) and a lap
sim showed ~2.9 s per lap gained with aero
([Umicore Luna slides](https://www.slideshare.net/slideshow/how-to-gain-3-seconds-per-lap/57962941));
a CFD-only thesis puts a maximal full package at CL·A ~5.75 m², CD·A ~2.73 m², 32.6 kg
([Lisbon](https://repositorio.ulisboa.pt/bitstreams/8fc310e3-e042-44bd-9194-cb10ccc56386/download),
not opened). On-track load-cell drag for a full-aero car: ~523 N at 80 km/h
([Dewesoft / Maribor](https://dewesoft.com/blog/testing-aerodynamics-on-formula-student)).

[aero/aero_tradeoff.py](aero/aero_tradeoff.py) turns those into the trade-off (404 kg car + driver,
16.8 kWh usable, 15 kW average at pace without aero; speeds uniform 40–80 km/h for autocross and
60–130 km/h for a track day):

| Package              | Extra drag, autocross | Run time, autocross | Extra drag, track day | Run time, track day | Grip at 60 / 100 km/h |
| -------------------- | --------------------- | ------------------- | --------------------- | ------------------- | --------------------- |
| Bodywork only        | —                     | ~67 min             | —                     | ~67 min             | +1% / +3%             |
| Bodywork + undertray | +0.4 kW               | ~66 min             | +1.4 kW               | ~61 min             | +5% / +15%            |
| Full (wings)         | +2.5 kW               | ~58 min             | **+10 kW**            | **~40 min**         | +14% / +39%           |

- **The undertray is nearly free.** ~15% more grip at 100 km/h for ~1 kW. The side-pod layout
  already gives a flat-sided, low floor for it.
- **Wings are a real choice.** They add ~40% grip at 100 km/h but cut track-day run time by about a
  third, still above the 30 min floor (R2) but well short of 60. In autocross the cost is small.
- Gearing caps top speed at ~131 km/h either way (6:1); with wings, drag nearly meets the motor's
  power there.
- These are steady-state estimates, not a lap simulation; faster cornering also uses more energy.

## Recommendation: floor now, wings as a bolt-on

1. **Build in from the start:** nose cone, side-pod fairings with a radiator duct, a flat undertray
   at ~40 mm ride height, and diffuser tunnels behind the side pods. They're low-drag, light, and
   shape the frame and floor, so they're hard to add later.
2. **Design hard points for wings now, build them later.** Rear-wing posts to the rear frame and a
   front-wing mount on the nose, sized for T 8.3 loads. Fit wings once the car runs and logs energy
   use; take them off for long track-day sessions.
3. **Lengthen the car modestly:** wheelbase **1750 mm** (top of R3, George OK'd longer on
   2026-12-06). It gives the floor more area and the rear frame more room for the radiator and wing
   posts; going further costs frame mass and autocross agility.

## Build approach (for a non-expert)

- **Bodywork and undertray:** flat or single-curve panels in aluminium composite panel or 1–1.5 mm
  aluminium, riveted to tabs on the frame; a fibreglass wet layup over a foam plug for the nose. Not
  sourced or priced yet.
- **Wings, later:** buy elements or a kit rather than lay up carbon; aluminium-skinned elements over
  ribs are the fallback. Not researched yet.
- **Watch for:** ride-height and pitch sensitivity of the undertray (stiffer springs, fixed ride
  height), wing-mount flex (T 8.3 deflection test), and side-pod bodywork starving the radiator.

## Modelled

[proto-chassis](proto-chassis/) draft 2 models the floor package (`side_pods-floor`) and the
optional wings (`side_pods-full`); every device sits inside the T 8 limits above.

## Next steps

- Read a primary source for CL·A and CD·A of an undertray-only car (the biggest uncertainty here).
- Price aluminium composite panel, aluminium sheet and a fibreglass nose.
- Size the wing hard points for the T 8.3 loads in Phase 2 FEA.
- Check the side-pod inlet area against the radiator's airflow need.

## Sources

- [Formula Student Rules 2026 v1.0](https://www.formulastudent.de/fileadmin/user_upload/all/2026/rules/FS-Rules_2026_v1.0.pdf)
  (T 2.1, T 2.4, T 8)
- [Umicore Luna: how to gain 3 seconds per lap](https://www.slideshare.net/slideshow/how-to-gain-3-seconds-per-lap/57962941)
- [Dewesoft: testing aerodynamics on Formula Student (Maribor)](https://dewesoft.com/blog/testing-aerodynamics-on-formula-student)
- [Lisbon thesis, FSAE aero package (CFD)](https://repositorio.ulisboa.pt/bitstreams/8fc310e3-e042-44bd-9194-cb10ccc56386/download),
  not opened
- [Valladolid thesis, diffuser](https://uvadoc.uva.es/bitstream/handle/10324/15022/TFM-I-68.pdf?sequence=1),
  not opened
