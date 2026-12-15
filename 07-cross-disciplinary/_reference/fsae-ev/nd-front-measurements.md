# MX-5 ND front crossmember and steering rack: measurement sheet

Decides the single-seat cockpit (design-spec D22, 2026-12-11): can the driver's legs pass **over**
the ND front crossmember and steering rack (wheelbase ~2,090 mm, est.), or does the footwell have to
sit **behind** the ND front subframe (~2,920 mm, est.)? The saved ND service pages give only the
crossmember's body-mount points, not its centre-section height or the rack position, so this needs a
tape measure.

**Go / no-go (est., from the drafts' seating model):** the legs pass the crossmember zone at roughly
60 mm below to 20 mm above the front wheel centre. Legs-over works only if the **tops** of the
crossmember centre section and of the steering rack (including the EPS motor and boots) sit at least
~60 mm below the wheel centre, plus room for a floor tube. Everything below is measured **relative
to the front wheel centre**, so the car's ride height doesn't matter.

## Where to measure

- **Best:** a used ND front crossmember (subframe) with the rack still on it, on the floor or a
  bench. D17 already planned to buy the ND subframes; this measures before the frame is drawn.
- **Quick check:** any 2016+ MX-5 (soft top or RF), on flat ground, wheels straight. The front
  crossmember under cover hides the centre section. The engine sits above the crossmember, so its
  top isn't visible on a complete car: measure what can be seen and note it.

## Measurements

| #   | What                                                                                               | Value (mm) |
| --- | -------------------------------------------------------------------------------------------------- | ---------- |
| 1   | Front wheel centre height above the ground (complete car) or above the bench (subframe: hub axis)  |            |
| 2   | Crossmember centre section: **top** surface at the car's centreline, height                        |            |
| 3   | Crossmember centre section: bottom surface at the centreline, height                               |            |
| 4   | Crossmember centre section: front and rear faces, fore-aft from the front axle line (+ = rearward) |            |
| 5   | Steering rack: **top** of the rack housing / EPS motor (highest point), height                     |            |
| 6   | Steering rack: rack axis fore-aft from the front axle line (+ = rearward)                          |            |
| 7   | Steering rack: lateral extent of the EPS motor (which side, how far from the centreline)           |            |
| 8   | Steering pinion / intermediate-shaft joint: position and height                                    |            |
| 9   | Lower-arm inner pivots, front and rear: fore-aft and height                                        |            |
| 10  | Any part of the crossmember that rises above #2 between the lower-arm mounts (towers, brackets)    |            |

Photos from the side and from above with a tape in shot make the numbers checkable later.

## How the numbers get used

Heights become `z − wheel-centre height`, positions become `x` from the front axle, and both go into
`proto-chassis/single_layouts.py` as the front-subframe clash envelope, replacing the current box
estimate (x −250..250, z 120–420).
