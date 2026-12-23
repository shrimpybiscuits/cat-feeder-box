# Cardboard test box (v2 size)

Parts for trying the v2 design on a 4 mm cardboard mockup. **Nothing here has been printed or test-fitted.**

## Cardboard
Outside size: 630 x 390 x 450 mm.

| Panel | Qty | Size |
|---|---|---|
| Sides | 2 | 630 x 446 mm |
| Front and back (fit between the sides) | 2 | 382 x 446 mm |
| Top (sits on the walls) | 1 | 630 x 390 mm |

| Hole | Width x height | Position |
|---|---|---|
| Entry door, front | 235 x 279 mm | Centered (73.5 mm each side), bottom edge 35.5 mm above the floor |
| Exit door, right side facing the front | 235 x 279 mm | Starts 95.5 mm from the front edge, bottom edge 35.5 mm above the floor |
| Feeder, back | 200 x 254 mm | Centered (91 mm each side), from the floor. Measure your feeder first |

## Door frames
Each frame clamps the cardboard between a flanged front piece and a back ring. The finished opening is 210 x 270 mm, so the normal v2 door flaps fit.

| Print | Copies |
|---|---|
| `door-frames/frame_lower_PRINT-2.stl` | 2 |
| `door-frames/frame_upper_ENTRY_print-1.stl` | 1 |
| `door-frames/frame_upper_EXIT_print-1.stl` | 1 |
| `door-frames/ring_lower_PRINT-2.stl` | 2 |
| `door-frames/ring_upper_PRINT-2.stl` | 2 |
| `../stl/door_flap.stl` (entry) | 1 |
| `../stl/exit_flap.stl` (exit) | 1 |

PETG, 2 walls, 15% infill, 0.28 mm layers, no supports, no brim (pieces are 262 mm wide).

Hardware: 30 M3 x 16 screws with nuts, and 4 M3 x 20 screws for the hinges.

1. Put the entry frame in from outside the box, and the exit frame in from inside. The entry door then swings in and the exit door swings out.
2. Fit the ring on the other side, poke the screw holes through the cardboard using the ring as a guide, and bolt it together.
3. Screw the hinges in from inside the doorway. They cut their own thread, so stop when snug.

To regenerate the STLs: `python3 build_frames.py` (needs numpy, manifold3d, trimesh).

The lip built into the exit frame is what stops a cat pushing in through the exit door. There is no separate blocker to print.

## Servo holder (SG90)
Print `servo/servo_holder_print-1.stl` once. It uses two of the entry frame's own screws, so the frame's front flange is the plate on the other side of the cardboard.

- From outside, facing the front, it goes at the bottom right of the entry door, on the inside of the box.
- Put it over the ring, on the bottom corner screw and the first screw above it. Nuts go on top of the holder.
- Drop the servo between the posts with its shaft pointing toward the cardboard and nearer the bottom post. Use the small screws that came with it.
- The horn must be about 18 mm long. Locked, it points at the door. Unlocked, it is turned about 60 degrees up. Set the angles in the firmware before fitting the horn.

## Grid sections
Each is 4 x 4 of the v2 large holes (about 5 cm), or the same area in small holes (about 2.5 cm). Print `grid_large` x2, `grid_small` x2 and `grid_ring` x4 from `grids/`. The grid goes in from outside, and the ring goes on inside.

Cut each hole 208 mm wide x 196 mm tall:

| Grid | Panel | Position |
|---|---|---|
| Large 1 | Left side | Starts 60 mm from the front edge, 60 mm above the floor |
| Small 1 | Left side | Ends 50 mm from the back edge, 60 mm above the floor |
| Small 2 | Right (exit) side | Ends 50 mm from the back edge, 60 mm above the floor |
| Large 2 | Top | Centered, 208 mm along the box's length |

## Feeder pad frame
This holds the box in place around the feeder's RFID pad. Print from `feeder-pad/`: `pad_frame_with_holes` x1, `pad_spacer` x2, `pad_outside_plate` x2.

On each side of the feeder opening, stack from inside to outside: frame ear, spacer, cardboard, outside plate. Use M3 x 20 screws. The holes are 108.5 mm either side of center, 14 and 34 mm above the floor. The pad size came from a photo and a measurement, so check it against your feeder: the pocket is 194 mm wide.

## RFID options to test
The RDM6300 reads up to about 50 mm, and best when the tag is flat-on to the coil. The stock coil is listed at about 46 x 33 x 3 mm, and the case pocket is 50 x 37 mm. Measure yours. Use one reader with one coil at a time.

| Option | Print | Idea |
|---|---|---|
| A. Coil case | `rfid/A_coil_case` | Tape or screw it anywhere to find where the tag reads. **Try this first** |
| B. Slanted head | `rfid/B_slant_head`, `../stl/reader_base`, `../stl/reader_riser` | Coil taped behind a 45 degree face, for a tag that hangs or lies flat |
| C. Big loop | `rfid/C_loop_frame` x1, `C_loop_foot` x4 | Cat walks through a 160 x 238 mm loop, so the tag can be at any height. Needs a hand-wound coil |
| D. Post | `../stl/reader_base`, `reader_riser`, `reader_post` | v2 design: coil lies flat under the cat's chest |
| E. Ridge | `../stl/reader_base`, `reader_riser`, `reader_ridge` | v2 design: wide ridge the cat steps over |
| F. Arch | `../stl/reader_base`, `reader_arch` | v2 design: coil in the side of a gate |

Option C is an experiment. The coil's inductance has to match the stock coil, so measure that with an LCR meter. About 25 turns of thin enameled wire is a rough starting guess, and it may not read a tag at the middle of the loop.

The reader base bolts to the two holes below the entry door in the frame.

## One plate of small parts
`plates/plate_small-parts_print-1.3mf` has the coil case, servo holder and all the feeder pad parts on one plate. Don't auto-arrange it, because the small parts sit inside the pad frame. The door frames, flaps, grids and grid rings need a plate each.

## Screws for everything
- 54 M3 x 16: 30 door frames (including servo holder and reader base), 24 grids
- 10 M3 x 20: 4 hinges, 4 feeder pad frame, 2 loop feet
- 60 M3 nuts (hinge screws don't need them)
- 4 short M3 screws if you use a reader riser

To regenerate these STLs: `python3 build_parts.py`.
