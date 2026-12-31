# LoRaPlug Rev0 v1

![Both sides](LoRaPlugRev0-preview.png)

E220-900T22S LoRa board that solders onto the 10-pin rear header of a CHGame **Rev0**. The arm sits on the header and
crosses the power switch. The leg lies over the printed pin list, beside the battery connector. 53.5 x 37 mm, 2 layers.

**Not built or tested yet.** 

| Header | MCU | Radio pad |
|---|---|---|
| GND | | GND |
| 3V3 | | 25 VCC |
| GPIO1 | PC0 | 20 M0 |
| GPIO2 | PC3 | 21 M1 |
| GPIO3 | PA0 | 24 AUX |
| TX | PA2 | 22 RXD |
| RX | PA3 | 23 TXD |
| GPIO4, SDA, SCL | | not connected |

This is the wiring in Vector Zone's `Link.h`, so Rev0 games need no change.
R1/R2 pull M0 and M1 high, which is the radio's configuration/sleep mode, until a game drives them.

## Fit check

The outline was checked against a photo of a real Rev0 with a tape measure on it: about 2 mm clear of the battery
connector and at least 2 mm clear of the case wall. See
`LoRaPlugRev0-fit-photo.png`. To check yours, print `LoRaPlugRev0-fit-dummy.stl` (3D) or
`LoRaPlugRev0-1to1.pdf` at 100 % (paper).

## Order

Upload `LoRaPlugRev0-gerbers.zip`. 2 layers, 1.6 mm, any finish. No special options.

## Assemble

1. Unplug the battery.
2. Solder C1-C3 and R1-R2, then U1 with its ANT end away from the header.
3. Put Kapton tape or thin foam under the leg.
4. Slide the board over the header, parts facing you, **"THIS SIDE TO CHGAME" down, GND at the power switch**. Flipped over, the
   pin order is reversed. The board rests on the header's plastic.
5. Solder the ten pins and trim them flush.
6. Check that 3V3 is not shorted to GND, that header TX reaches radio pad 22 and that RX reaches pad 23.
7. Plug the antenna in **before** power.

## Case

The parts reach about 7 mm above the CHGame's board, so the stock back (5.7 mm) will not close. The block
inside the back at the power switch must be cut down too, because the arm passes over the switch.

## Files

`build_sch.py` and `build_pcb.py` generate the KiCad 7 project; `check.sh` rebuilds and rechecks everything.
Rules: 0.25 mm track, 0.2 mm gap, 0.6/0.3 mm vias.
