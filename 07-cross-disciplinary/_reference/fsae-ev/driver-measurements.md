# Driver measurements

For [design-spec.md](design-spec.md) R1 / D6. The prototype model
([proto-chassis/chassis.py](proto-chassis/chassis.py)) sizes the cockpit from **estimates** derived
from height alone. These measurements replace them. Measure each person who will drive, in the
clothes and shoes they'd drive in.

## How to measure

Two people, a tape measure, a hard flat seat (a bench or a box, not a sofa), a wall, and a bathroom
scale. Record in millimetres if possible.

| #   | Measurement             | How                                                                                           | Replaces in the model                    |
| --- | ----------------------- | --------------------------------------------------------------------------------------------- | ---------------------------------------- |
| 1   | Height                  | Standing, back to the wall, no shoes                                                          | `STATURE`                                |
| 2   | Weight                  | In driving clothes                                                                            | `DRIVER_MASS`                            |
| 3   | Sitting height          | Sitting upright on the hard seat, back to the wall: seat surface to top of the head           | `SEATED_FRAC` (est. 0.52 × height)       |
| 4   | Sitting height, helmet  | As 3, wearing the helmet you'd race in                                                        | `HELMET_R` (est. 150 mm)                 |
| 5   | Shoulder height, seated | As 3: seat surface to the top of the shoulder, where the harness strap would sit              | `SHOULDER_Z` (harness bar, est.)         |
| 6   | Hip width, seated       | Sitting, widest point across the hips and thighs                                              | `HIP_HALF` (est. 215–225 mm half-width)  |
| 7   | Shoulder width          | Standing, widest point across the shoulders (arms relaxed)                                    | Cockpit width at the main hoop (checked) |
| 8   | Leg length              | Sitting on the floor, back to the wall, legs straight, shoes on: wall to the back of the heel | `LEG_FRAC` (est. 0.59 × height)          |
| 9   | Shoe length and width   | The driving shoe, outside dimensions                                                          | Pedal spacing and footwell width         |
| 10  | Elbow-to-fingertip      | Standing, arm bent 90°: back of the elbow to the tip of the middle finger                     | Steering wheel distance (checked)        |

## Record

| Driver | 1 Height | 2 Weight | 3 Sitting | 4 Sitting, helmet | 5 Shoulder | 6 Hips | 7 Shoulders | 8 Leg | 9 Shoe L × W | 10 Forearm |
| ------ | -------- | -------- | --------- | ----------------- | ---------- | ------ | ----------- | ----- | ------------ | ---------- |
|        |          |          |           |                   |            |        |             |       |              |            |
|        |          |          |           |                   |            |        |             |       |              |            |

## What changes when they're in

- Helmet clearance to the roll-hoop line (FS 2026 T 3.x, ≥ 50 mm) is re-checked for the tallest
  sitting height with a helmet (measurement 4). That sets the main hoop height.
- Shoulder height (5) sets the shoulder-harness bar height, which the stress analysis sizes for 13
  kN per mount.
- Leg length (8) sets the pedal-box adjustment range (the model needs ~100 mm today).
