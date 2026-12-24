# RFID cat feeder box

> **Newer version:** the bigger, thin-grid box is in [`v2/`](v2/README.md). It is an untested draft. The rest of this page describes the original box.

A 3D-printed enclosure for a Petlibro One RFID feeder, with an open main entry and an exit flap on one side.

> **The main entry has no door now**, so the box no longer keeps other cats out by itself. The porch, sketch, electronics and door logic below belong to the earlier locking door, which is in the git history. The porch would stand in the open doorway, so don't fit it.

![Assembled box](docs/preview.png)

## What's here

| Folder | Contents |
|---|---|
| `stl/` | 18 print-ready parts, each already lying print-side down |
| `scripts/` | Python that generates the STLs (`build.py`, `geom.py`); needs only numpy |
| `firmware/feeder_door/` | ESP32 Arduino sketch for the door |
| `docs/` | Preview renders |

## The box

- 42 x 26 x 30 cm outside, 1 cm walls, panels meet in 5 mm grooves and are held with small wood screws.
- Every panel is split to fit a 270 x 270 mm bed. Split pieces overlap 16 mm at half thickness; glue those joints.
- Front wall: open main entry, 14 cm wide, no door and no sill. Its top is 29 cm above the ground, level with the underside of the lid. The wall is two legs joined by a 5 mm strip that sits in the lid's groove; handle part 06 gently until the lid is on. Part 05 is both legs in one file.
- Back wall: 19 x 14 cm opening for the feeder. The floor is a 1 mm skin under the tray and RFID pad.
- Side walls: circle-and-oval pattern. One has an exit-only flap, slotted like the walls. Its opening runs from 4 cm to 29 cm above the ground, with the wall and inward-swing stop kept below it.
- Top: open grid.
- Porch (not used with the open entry): hollow wedge outside the door that holds the reader coil behind a 45 degree face.
- Hinge bar: one 3 mm rod, 168 mm long.

Print one of each part, except the porch.

### Fitting the exit flap

This works with the walls up and the lid on.

1. Slide the rod through the flap so 16 mm sticks out on each side.
2. From inside the box, tilt the bottom of the flap out through the opening.
3. Push the rod ends into the two slots on the inside face of the wall, all the way to the back.
4. Glue the rod ends into the slots. Keep glue off the flap so it swings freely.

## Electronics

- ESP32 dev board
- RDM6300 125 kHz reader with its coil, plus an EM4100 tag for the collar
- SG90 servo
- Reed switch and a small magnet on the flap
- 1k and 2k resistors (voltage divider on the reader's data line)

Wiring and setup steps are in the comments at the top of the sketch.

## Door logic

1. An allowed tag unlocks the door and starts a 15 second timer. Another read restarts it.
2. If the flap opens, the timer stops.
3. Once the flap has read closed for one second, the door locks.
4. If the timer runs out and the flap never opened, the door locks.
5. The servo never moves to locked unless the flap reads closed.

## Status

The STLs pass a watertight check, but nothing here has been printed or test-fitted yet, and the sketch has not been compiled or run. Servo post height, horn length and coil position are estimates to tune on the real parts.

## Regenerating the STLs

```
cd scripts
python3 build.py
```
