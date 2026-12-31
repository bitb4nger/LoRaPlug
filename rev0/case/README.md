# CHGame Rev0 case v2, with room for LoRaPlug Rev0

![Case halves](case-preview.png)

About 94 x 57 x 16 mm closed. **Not test-printed yet.** The two halves only fit each other, not the original case.

| File | What it is |
|---|---|
| `Clip_Test.stl` | Print first: one clip and its slot, to check the snap |
| `CHGame_Rev0_Back_LoRa_v2.stl` | Back, 10.2 mm deep inside, with board supports |
| `CHGame_Rev0_Front_v2.stl` | Front, with a relief for the header solder joints |
| `Power_Switch_v2.stl` | Power switch cap. Fits this case **and the original one** |
| `build_case.py`, `build_switch.py` | What generated them |

The D-pad, A/B and Start/Select buttons are the original ones and are not in this folder.

## Credit

Based on the original CHGame Rev0 case by Kevin Bates ([bateske](https://github.com/bateske)), who designed the CHGame and
shared the 3D print files on the Arduboy forum. The front half is a modified version of his.

## Changes from the original

- Five spring clips replace the two corner tabs that snapped off. Open it at the two pry slots on the long edges.
- The rim is 1.6 mm thick instead of 0.8.
- Supports under the CHGame board (three corners) and the LoRa board (two steps). The LoRa steps expect the board to sit
  on the header's plastic.
- Header solder and pin ends must be under about 2 mm on the screen side.
- Wider switch opening: the original left no spare travel, so the cap hit the case before the switch clicked.
- No antenna hole. Stick the flex antenna flat on the floor between the radio and the buzzer horn, away from the battery.

## Printing

Files are already oriented. No supports, 100 % scale, 4 walls so the clips print solid.

## Rebuilding

`python3 build_case.py FOLDER`, where FOLDER holds the original `Top Case.stl` and `Bottom Case.stl` from the CHGame
forum post. They are not included here. Needs trimesh, manifold3d, shapely, scipy, networkx and mapbox_earcut.
