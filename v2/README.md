# Cat feeder box v2 (untested draft)

A bigger box made of a thin, glued, printed grid. It's meant to be about as tough as a cardboard box: it can flex when a cat bumps it, and it isn't built for a cat to stand on.

**Nothing here has been printed or test-fitted. Try the size with a cardboard mockup first, and have someone qualified check the design before a cat uses it.**

![Box and reader options](../docs/v2-overview.png)
![One side wall](../docs/v2-side-wall.png)

| Folder | Contents |
|---|---|
| `stl/` | One file per shape, lying print-side down |
| `3mf/` | Every piece laid out on 30 plates for a 270 x 270 mm bed. Includes all three reader options, so skip the ones you don't want |
| `source/` | Editable Partdown source |

## Size
- Outside: 63 x 39 x 45 cm
- Door openings: 21 x 27 cm. A 5 mm lip leaves a clear gap of about 20 x 26.5 cm
- Feeder opening: 20 cm wide x 25.4 cm tall
- Holes: about 5 cm, and about 2.5 cm low down near the bowl

## Print
PETG, 2 walls, 15% infill, 0.28 mm layers, no supports. About 1.5 kg with one reader post.

| Print | Files |
|---|---|
| 1 each | `exit_front_low`, `exit_front_high`, `exit_middle_low`, `exit_middle_high`, `front_left_low`, `front_left_high`, `front_right_low`, `front_right_high`, `pad_frame`, `door_flap`, `exit_flap` |
| 2 each | `side_front`, `side_middle`, `side_bowl`, `side_back`, `back_low`, `back_high`, `lid_front`, `lid_middle`, `lid_back`, `floor_tie` |
| Reader, pick one | Post: `reader_base`, `reader_riser`, `reader_post`. Ridge: `reader_base`, `reader_riser`, `reader_ridge`. Arch: `reader_base` and `reader_arch` |

**Fit test (print first):** `side_front` and `side_middle`. They join each other, and you need two of each anyway.

## Hardware
- 4 M3 x 20 socket head screws (hinges)
- 2 M3 x 12 screws (reader base)
- 4 short M3 screws (reader post)
- Glue that bonds PETG
- Electronics as in the main README

## Gluing order
1. Build each wall and the top flat on a table. Pieces overlap, and small pegs line them up. Lay down the pieces with the lower half of each overlap first.
2. Stand the walls up. Tabs on the sides fit into slots on the front and back.
3. Glue the pad frame to the back wall, then the floor ties to the pad frame and side walls.
4. Fit the servo, wiring and flaps. The hinge screws go in from inside each doorway.
5. Glue the top on last.

## Known limits
- Rough computer estimate: a side wall holds about 1.05 to 1.1 times a 3 kg push on a hand-sized spot, flexing about 3 cm. There is little to spare, and a weak print could break at under half that. It hasn't been compared with real cardboard.
- The glued seams, front wall and exit wall only had simpler checks.
- Not measured yet: how far the feeder's bowl reaches in (120 mm assumed), and the servo and its arm.
