# Cat feeder box v2 (untested draft)

A bigger box with interlocking wall sections glued around 1/2 inch square wooden strips. **Nothing here has been printed or test-fitted. Print the fit test first, and have someone qualified check the design before a cat uses it.**

![Box and reader options](../docs/v2-overview.png)
![Wall seams](../docs/v2-wall-seams.png)

| Folder | Contents |
|---|---|
| `stl/` | One file per part, lying print-side down (no slicer settings) |
| `3mf/` | The same parts on 35 plates for a 270 x 270 mm bed, with wall and infill settings |
| `source/` | Editable Partdown source |

The 3MF plates include all three reader options (post, ridge, arch) and a riser for both the post and the ridge. Print only the one you want.

## Size
- Outside: 63 x 39 x 45 cm
- Doors: 21 cm wide x 27 cm tall
- Feeder opening: 20 cm wide x 25.4 cm tall

## Print
PETG on a QIDI Q2, 0.28 mm layers. The strength estimates need these settings, which an STL doesn't carry:
- Walls and lid: 3 walls, 30% infill
- Door flaps: 3 walls, 15% infill
- Everything else: 2 walls, 15% infill

About 3.5 kg in all, with one reader post.

## Fit test (print first)
`left_front_low.stl` and `left_middle_low.stl`, plus a short piece of strip.

## Wood
1/2 x 1/2 inch square strips. Five 48 inch lengths, plus one spare:

| Pieces | Length |
|---|---|
| 9 | 400 mm |
| 2 | 364 mm |
| 7 | 178 mm |
| 1 | 160 mm |
| 2 | 104 mm |

## Hardware
- 48 M3 bolts and nuts: 16 corners, 20 lid, 10 floor, 2 reader base
- 3 mm steel rod for the hinges: 2 pieces, 226 mm each
- Electronics as in the main README

## Assembly
1. Glue the short level strips between the lower and upper sections.
2. Push neighboring sections together so the clips interlock, then slide the glued long strips in from the top. Fit each flap and its hinge rod as the two halves of its door wall come together.
3. Join the lid halves with their short strips, then slide in the two long ones from the side.
4. Bolt the corners, lid and floor.

## Known issues
- The locked entry door falls short of the strength target (1.49 against 2), because the lock holds one bottom corner.
- The lid falls short of the target for a hard landing (1.64 against 2).
- The strength figures are computer estimates. They assume the glue holds and leave out sudden impact.
- Not measured yet: how far the feeder's bowl reaches in (120 mm assumed), and the servo and its arm.
