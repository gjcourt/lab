# Toy car garage (02-016)

Parametric model of the garage in [02-016](../../02-016-toy-car-garage.md). Draft 1, 2026-12-07.

Run: `~/.venvs/cadquery/bin/python garage.py`

| Output                      | What                                                       |
| --------------------------- | ---------------------------------------------------------- |
| `out/garage-views.png`      | 3-D views with and without the toys                        |
| `out/garage-elevations.png` | Front elevation and centre section, with level heights     |
| `out/cut-list.md`           | Every part with cut sizes in inches and mm, and sheet area |
| `out/garage.step`           | The assembly, for Onshape or any CAD tool                  |
| `out/garage-3d.html`        | Interactive 3-D viewer (open in a browser; uses three.js)  |

![views](out/garage-views.png)

![elevations](out/garage-elevations.png)

## Construction

- **Carcass:** 3/4" Baltic birch sides; bottom, decks and top in 1/4"-deep dados in the sides. 1/4"
  back in an 8 mm rabbet, glued and pinned to every deck so the case can't rack.
- **Big-toy bays:** two 1/2" dividers per level in 1/8"-deep stopped dados. They also hold up the
  middle of the deck above.
- **Medium levels:** a 3/4" step panel across the back half raises the back row (tiered). 1/4" lane
  strips, 1/2" tall, separate 8 lanes per row.
- **Top deck:** 1/4" lane strips, 3/8" tall, make 17 Hot Wheels lanes, each holding 4 cars nose to
  tail behind an open road. A 3/4" x 3/4" maple lip on the back and sides stops cars falling behind
  it.
- **Banding:** 1/4" maple on every front plywood edge; 1/4" roundover on everything.
- **Anchor:** an anti-tip strap from the back panel to a wall stud.

## Assumptions to check

- Plywood thicknesses are nominal (18, 12 and 6 mm). Baltic birch varies; measure the sheets and set
  `T18`, `T12` and `T6` before cutting, since the dados and the deck lengths depend on them.
- Toy sizes are George's estimates; the medium cars are modelled at 75 x 150 x 51 mm and Hot Wheels
  at 32 x 75 x 30 mm. Wider Hot Wheels (some trucks run ~40 mm) won't fit the 1 7/16" lanes; drop to
  15 lanes (`HW_LANES`) if that's a problem.
- Clearances: 11/16" over the big toys; 2 1/8" over the medium cars in the front row, 1 7/16" in the
  raised back row.
