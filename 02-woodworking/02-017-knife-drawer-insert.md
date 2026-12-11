---
title: 'Knife Drawer Insert'
number: '02-017'
category: 'woodworking'
difficulty: 'Medium'
time_commitment: '1-4 weeks'
target_skills: 'Deep Kerfing, Face Lamination, Mitred Splined Boxes, Prototyping in Plywood'
status: 'In Progress'
depends_on:
  - hardware/table-saw
  - hardware/band-saw
  - hardware/planer
---

# Knife Drawer Insert

## Description

A hard-maple insert for the kitchen knife drawer that holds the whole collection
([knives catalog](https://github.com/gjcourt/life/tree/main/collections/knives), private) without
any blade touching another, a wall or the drawer. Tips are protected by geometry, not padding: each
handle stops against a block face, so the tip always ends short of the back wall however hard the
drawer closes.

Drawer: 666 x 507 inside, 83 sides, 125 clearance above the drawer bottom.

## Decision (2026-12-09): hybrid

George chose the hybrid, "with the option to create multiple blocks". It keeps draft 6's layout and
builds each block from solid wood with a saw kerf per knife, like the walnut insert in his
inspiration photo. 3-D model, all three designs plus the block types side by side:
[`_reference/knife-drawer-insert/knife-drawer-3d.html`](_reference/knife-drawer-insert/knife-drawer-3d.html)
(live: [artifact](https://claude.ai/artifact/Xd2oGHFGFz1KKgJXwe4pND)).

- Three blocks at draft 6's depths, pitches and positions (190, 270, 328 deep; 35 knives), with the
  same rest bars, rod channels and shears tray.
- Each block is solid: 70 tall for 40 behind the face, sloping to 52 at the back wall, with a
  rounded nose. Kerfs alternate 64 deep (low lanes) and 29 deep (raised lanes), so every other knife
  rides 35 higher and handles stack, as in draft 6.
- Stock: 12/4, or 4/4 boards glued face to face.
- Construction is open: each block from one piece with deep kerf cuts, or from multiple pieces glued
  up with the same profile (as draft 6's dividers and floor strips).
- Checks with stand-in knives: raised handles overlap the face by 8, low handles by 43; a raised
  blade is held 11 deep at the back end.

## Earlier design: draft 6 (2026-11-14)

Shop drawing:
[`_reference/knife-drawer-insert/shop-drawing-draft-6.html`](_reference/knife-drawer-insert/shop-drawing-draft-6.html)
(live: [artifact](https://claude.ai/artifact/KW2MqMUTsC8c4mD4gcuqC1)). All dimensions mm.

- A 3/8" mitred, splined maple tray with a 1/4" plywood floor. Two rod channels at the left and a
  shears tray in front of the short block.
- Three drop-in slot blocks against the back wall, each a glued stack of dividers and floor strips
  (no notches or fins). Blocks lift out for cleaning.

| Block  | Depth from back wall | Slots | Pitch | Holds                  |
| ------ | -------------------- | ----- | ----- | ---------------------- |
| Short  | 190                  | 16    | 14    | petty, bunka, nakiri   |
| Medium | 270                  | 14    | 16    | 210-240 gyuto          |
| Long   | 328                  | 5     | 16    | 270-300 suji, yanagiba |

- Every other slot lifts its knife 35 mm (41 mm floor strip versus 1/4"), so handles stack instead
  of colliding. Dividers are 82 tall: high slots hold 41 of the blade, low slots 76.
- An 18 mm maple rest bar under the low handles stops them rocking back.
- Capacity: 35 knives (16 short, 14 medium, 5 long), two rods and the shears.
- About 10 bd ft of rough (not surfaced) 4/4 hard maple; rough stock yields two 3/8" leaves.
- Finish: hardwax oil. Pre-finish slot faces before glue-up.

### Alternative: stepped block from George's template (2026-11-15)

[`_reference/knife-drawer-insert/stepped-block-profiles.html`](_reference/knife-drawer-insert/stepped-block-profiles.html)
(live: [artifact](https://claude.ai/artifact/6ii5ZTBtFZNBD4Ebs2ZQEN)). George's cardboard template
is a single stepped block: a 60 mm front step, then a second 60 mm step that the short knives' heels
rest against on a 22 mm floor strip. As cut it is 375 long, which leaves 110 in front for handles
that need 135-142; shortened to 347, a 300 gyuto tip ends 32 short of the back wall.

Superseded by the hybrid. A 3-D model of it showed one block depth for every lane leaves too little
room in front for handles and none for the shears.

## Open before cutting maple

- [x] Choose a design: hybrid (2026-12-09)
- [ ] Medium block: biggest 240 gyuto, handle front to tip, is 255 or less (estimated, not measured)
- [ ] Short block: bunka and nakiri, handle front to tip, are 175 or less
- [ ] Kerf width: thickest spine at the heel fits the kerf (3.2 in the model)
- [ ] Raised handles: 8 mm of face overlap is enough with the real handles
- [ ] Construction: one piece with deep kerfs, or multiple pieces glued up
- [ ] Deep kerfs: 64 on the table saw (10" blade limit) or the band saw

Settled in draft 6: rock-back (rest bars), slot depth (82), long block (311 longest, 17 clear),
handle widths (widest 25), counts.

## Exit Criteria

- [ ] Plywood prototype passes the checks in the shop drawing: tips clear when pushed hard, handles
      clear each other, each knife lifts out one-handed from the front, the drawer closes
- [ ] Maple insert built, finished and fitted; every knife in the catalog has a slot
- [ ] No blade touches another blade, a wall or the drawer

## Progress

- [x] Drawer measured; knife counts and handle widths (2026-11)
- [x] Shop drawing, draft 6 (2026-11-14)
- [x] Stepped-block template profiled (2026-11-15)
- [x] 3-D model; design chosen: hybrid (2026-12-09)
- [ ] Open measurements
- [ ] Plywood prototype
- [ ] Build

Related: a companion utensil drawer insert was drawn the same week
([artifact](https://claude.ai/artifact/DH7Q7wEQT1sHf6weHgEw7C)); it is not part of this project.
