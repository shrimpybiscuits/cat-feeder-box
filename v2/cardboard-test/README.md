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
