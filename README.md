# RFID cat feeder box

> **Newer version:** the bigger box with wooden-strip walls is in [`v2/`](v2/README.md). It is an untested draft. The rest of this page describes the original box.

A 3D-printed enclosure for a Petlibro One RFID feeder. Only the cat wearing the right tag can get in: an RFID reader outside the door unlocks a servo-blocked flap, and the flap always opens freely from the inside.

![Assembled box](docs/preview.png)
![Porch in front of the door](docs/preview-porch.png)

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
- Front wall: 14 x 14 cm door, hinge-rod channel, and two posts for an SG90 servo on the inside.
- Back wall: 19 x 14 cm opening for the feeder. The floor is a 1 mm skin under the tray and RFID pad.
- Side walls: circle-and-oval pattern. One has an exit-only flap; the two walls swap sides.
- Top: open grid.
- Porch: hollow wedge outside the door that holds the reader coil behind a 45 degree face.
- Hinges: 3 mm rod, about 200 mm (front door) and 245 mm (side exit).

Print `17_door-flap_print-2.stl` twice.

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
