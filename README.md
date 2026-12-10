# LoRaPlug v1

![LoRaPlug, top and back](LoRaPlug-preview.png)

An EBYTE E220-900T22S LoRa radio on a 22 x 34.6 mm board that plugs into the
CHGame Rev 1.5's two accessory connectors. Same radio and UART protocol as the
E220-900T22D you use on the Rev0 boards.

- **CN3 (UART)** carries the serial link and 3.3 V for the whole board.
- **CN2 (I2C)** drives a PCA9536 expander that does the M0, M1 and AUX pins
  Rev 1.5 has no GPIOs for, and switches the radio's power.
- The radio's antenna goes on **the module's own IPEX socket**. The board has
  no RF traces; the module's stamp ANT pad (pin 12) is left open.

## Files

| File | What it is |
|---|---|
| `LoRaPlug.kicad_pro/.kicad_sch/.kicad_pcb` | The KiCad 7 project (opens in KiCad 7, 8 and 9) |
| `LoRaPlug.pretty/`, `LoRaPlug.kicad_sym` | The module's footprint and symbol (project libraries) |
| `gerbers/` | Fab files: Gerbers and drill. Zip this folder and upload it |
| `BOM.csv` | Parts list |
| `LoRaPlug-schematic.pdf` | The schematic |
| `LoRaPlug-footprint-check-1to1.pdf` | Top copper at 1:1 for a paper check (below) |
| `build_sch.py`, `build_pcb.py` | Scripts that generated the design (KiCad 7 Python) |

## Pins

| CHGame CN3 | Board | | CHGame CN2 | Board |
|---|---|---|---|---|
| 1 GND | GND | | 1 GND | GND |
| 2 3.3 V | VIN, powers everything | | 2 3.3 V | not connected |
| 3 PA2 (TX) | module RXD (22) | | 3 SDA PC18 | PCA9536 SDA |
| 4 PA3 (RX) | module TXD (23) | | 4 SCL PC19 | PCA9536 SCL |

The cables run pin 1 to pin 1 (TX/RX are crossed on the board).

**PCA9536 at 0x41** (fixed address; nothing else on Rev 1.5's bus uses it:
CH211 0x34/0x35, INA226 0x40):

| IO | Pin | Function |
|---|---|---|
| IO0 | 1 | AUX, input (low = module busy) |
| IO1 | 2 | M1 |
| IO2 | 3 | M0 |
| IO3 | 5 | Radio power: **high = off** (P-FET gate) |

## Power-up behaviour

The PCA9536 starts with every IO as an input. R2/R3 then hold M0 = M1 = 0
(normal transparent mode) and R1 holds the P-FET on, so **the radio comes up
working with CN3 alone**. A game that never touches I2C still gets a radio in
whatever mode its registers were last saved in.

## Firmware

PCA9536 registers: 0 input, 1 output, 2 polarity, 3 config (1 = input).

```cpp
// Rev 1.5 path for Link.cpp's pinsInit / setMode / busy
#include <Wire.h>
static const uint8_t EXP = 0x41;
static uint8_t expOut = 0x00;                 // M0 = M1 = 0, radio on

static void expWrite(uint8_t reg, uint8_t v) {
    Wire.beginTransmission(EXP); Wire.write(reg); Wire.write(v); Wire.endTransmission();
}
static void pinsInit() {
    Wire.begin();
    expWrite(1, expOut);                      // output levels first...
    expWrite(3, 0xF1);                        // ...then IO1-IO3 outputs, IO0 (AUX) input
}
static void setModePins(bool config) {        // config = M0 = M1 = 1 (mode 3)
    expOut = config ? (expOut | 0x06) : (expOut & ~0x06);
    expWrite(1, expOut);
}
bool busy() {
    Wire.beginTransmission(EXP); Wire.write(0); Wire.endTransmission();
    Wire.requestFrom(EXP, (uint8_t)1);
    return Wire.available() && !(Wire.read() & 0x01);   // AUX low = busy
}
static void radioPower(bool on) {             // a real reset for a stuck link
    if (!on) { expOut &= ~0x06; expWrite(1, expOut); }  // M0/M1 low first
    expOut = on ? (expOut & ~0x08) : (expOut | 0x08);
    expWrite(1, expOut);
}
```

Before switching the radio off, also drive PA2 low (or make it an input),
or the module is back-powered through its RXD pin and won't really reset.
`radioPower(false)` then `radioPower(true)` is a hardware reset for the
"link lost until restart" case.

**Do not run the Rev0 `Link.cpp` on a Rev1/1.5 board unchanged.** It drives
PC0/PC3 (RIGHT/LEFT buttons on Rev1) and pulls up PA0 (HOST_EN on Rev 1.5).
Gate the pin code with `#if defined(ARDUINO_CHGAME_REV1)`.

## Before ordering

1. **Check the CHGame's CN2/CN3 connector.** The CHGame docs give the pin
   order (GND, 3.3 V, data, data, which matches Qwiic) but not the part.
   The board assumes 1.0 mm JST SH, the Qwiic connector. If yours is
   different, swap J1/J2's footprint and cable.
2. **Paper-check the module footprint.** Print
   `LoRaPlug-footprint-check-1to1.pdf` at 100 % (no "fit to page"), check
   the 10 mm scale, and lay the E220-900T22S on it when it arrives: the
   castellations should sit on the pads. The footprint comes from two
   independent community footprints that agree, not from Ebyte's drawing.

## Ordering and assembly

- JLCPCB/PCBWay: 2 layers, 22 x 34.6 mm, 1.6 mm (or 1.0 mm for a slimmer
  stack), any colour, HASL or ENIG. Upload the zipped `gerbers/` folder.
- Solder the **back first** (U2, Q1, R1-R3, C1-C4: hot air or a fine tip),
  then the two JST connectors, then the module last on top.
- Before powering: check VIN-GND and VMOD-GND aren't shorted, and that
  CN3 pin 3 reaches module pin 22 and pin 4 reaches pin 23.
- First power-up: the radio should answer with only CN3 connected. Then
  plug CN2 in and check `Wire` finds 0x41 alongside 0x34/0x35/0x40.

## Design checks

- KiCad DRC: 0 errors, 0 unconnected (rules: 0.2 mm track/space, 0.6/0.3 mm
  vias, 0.3 mm to the edge, which suits JLCPCB's standard process).
- The schematic's netlist matches the board's pads net for net.
