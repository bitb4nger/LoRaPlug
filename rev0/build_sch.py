#!/usr/bin/env python3
"""Writes LoRaPlugRev0.kicad_sch (KiCad 7), its symbol library, and the project files.

Every pin gets a short wire and a net label, so the drawing reads as a list of
named connections. Symbol UUIDs are fixed so that build_pcb.py can link the
footprints to them (KiCad's Update PCB from Schematic then matches cleanly).
"""
import math
import re
import uuid

import os
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
SYM = '/usr/share/kicad/symbols/'
NS = uuid.UUID('6f1d7a52-2c55-4b8e-9a7e-1c0ad1e0b0a0')


def uid(name):
    return str(uuid.uuid5(NS, name))


ROOT = uid('root')

# ------------------------------------------------------------------ custom symbol
E220 = '''(symbol "LoRaPlug:E220-900T22S" (in_bom yes) (on_board yes)
    (property "Reference" "U" (at -10.16 21.59 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Value" "E220-900T22S" (at -10.16 19.05 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Footprint" "LoRaPlug:E220-900T22S_Slim" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "https://www.lcsc.com/datasheet/lcsc_datasheet_2504101957_Chengdu-Ebyte-Elec-Tech-E220-900T22S_C970285.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "ki_description" "EBYTE LLCC68 868/915 MHz 22 dBm UART LoRa module, SMD 16x26 mm, IPEX + stamp-hole antenna" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "E220-900T22S_0_1"
      (rectangle (start -10.16 16.51) (end 10.16 -16.51) (stroke (width 0.254) (type default)) (fill (type background)))
    )
    (symbol "E220-900T22S_1_1"
PINS    )
  )'''
pins = []
def pin(kind, x, y, ang, name, num, hide=False):
    pins.append(f'      (pin {kind} line (at {x} {y} {ang}) (length 2.54){" hide" if hide else ""}\n'
                f'        (name "{name}" (effects (font (size 1.27 1.27))))\n'
                f'        (number "{num}" (effects (font (size 1.27 1.27)))))\n')
# left: the host side
for i, (num, name, kind) in enumerate([('20', 'M0', 'input'), ('21', 'M1', 'input'),
                                       ('22', 'RXD', 'input'), ('23', 'TXD', 'output'),
                                       ('24', 'AUX', 'output')]):
    pin(kind, -12.7, 10.16 - 2.54 * i, 0, name, num)
pin('power_in', 0, 19.05, 270, 'VCC', '25')
pin('passive', 12.7, 10.16, 180, 'ANT', '12')
for i, num in enumerate(['1', '3', '4', '5', '6', '7']):
    pin('no_connect', 12.7, 5.08 - 2.54 * i, 180, 'NC', num)
# GND: one visible pin, the others stacked on it
for i, num in enumerate(['2', '8', '11', '13', '14', '15', '16', '19', '26']):
    pin('power_in' if i == 0 else 'passive', 0, -19.05, 90, 'GND', num, hide=i > 0)
E220 = E220.replace('PINS', ''.join(pins))


def lib_symbol(libfile, name, libname):
    s = open(SYM + libfile).read()
    i = s.index(f'(symbol "{name}"')
    depth, j = 0, i
    while True:
        c = s[j]
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                break
        j += 1
    body = s[i:j + 1]
    return body.replace(f'(symbol "{name}"', f'(symbol "{libname}:{name}"', 1)


H1 = '''(symbol "LoRaPlug:CHGame_Rev0_H1" (in_bom no) (on_board yes)
    (property "Reference" "H" (at -5.08 15.24 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Value" "CHGame_Rev0_H1" (at -5.08 -16.51 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Footprint" "LoRaPlug:CHGame_Rev0_H1" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "CHGame_Rev0_H1_0_1"
      (rectangle (start -7.62 13.97) (end 7.62 -13.97) (stroke (width 0.254) (type default)) (fill (type background)))
    )
    (symbol "CHGame_Rev0_H1_1_1"
PINS    )
  )'''
pins = []
for i, name in enumerate(['SCL', 'SDA', 'RX', 'TX', 'GPIO4', 'GPIO3', 'GPIO2', 'GPIO1', '3V3', 'GND']):
    pin('passive', 10.16, 11.43 - 2.54 * i, 180, name, str(i + 1))
H1 = H1.replace('PINS', ''.join(pins))

LIBS = {
    'Device:R': lib_symbol('Device.kicad_sym', 'R', 'Device'),
    'Device:C': lib_symbol('Device.kicad_sym', 'C', 'Device'),
    'LoRaPlug:E220-900T22S': E220,
    'LoRaPlug:CHGame_Rev0_H1': H1,
}


def pins_of(body):
    """(number, x, y, angle) for every pin of a library symbol."""
    return [(m.group(5), float(m.group(1)), float(m.group(2)), float(m.group(3)))
            for m in re.finditer(r'\(pin \w+ \w+ \(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)[^\n]*\n'
                                 r'\s*\(name "([^"]*)"[^\n]*\n\s*\(number "([^"]+)"', body)]


# ------------------------------------------------------------------ parts
# ref: (lib_id, value, footprint, x, y, {pin: net}, extra fields)
PARTS = {
    'H1': ('LoRaPlug:CHGame_Rev0_H1', 'CHGame Rev0 header', 'LoRaPlug:CHGame_Rev0_H1', 60.96, 101.6,
           {'1': None, '2': None, '3': 'HOST_RX', '4': 'HOST_TX', '5': None, '6': 'AUX', '7': 'M1',
            '8': 'M0', '9': '3V3', '10': 'GND'}, {}),
    'U1': ('LoRaPlug:E220-900T22S', 'E220-900T22S', 'LoRaPlug:E220-900T22S_Slim', 127.0, 101.6,
           {'20': 'M0', '21': 'M1', '22': 'HOST_TX', '23': 'HOST_RX', '24': 'AUX', '25': '3V3',
            '2': 'GND', '12': None}, {'LCSC': 'C970285'}),
    'C1': ('Device:C', '47uF 6.3V', 'Capacitor_SMD:C_1206_3216Metric', 175.26, 76.2, {'1': '3V3', '2': 'GND'}, {'LCSC': 'C68361'}),
    'C2': ('Device:C', '10uF', 'Capacitor_SMD:C_0805_2012Metric', 193.04, 76.2, {'1': '3V3', '2': 'GND'}, {'LCSC': 'C15850'}),
    'C3': ('Device:C', '100nF', 'Capacitor_SMD:C_0603_1608Metric', 210.82, 76.2, {'1': '3V3', '2': 'GND'}, {'LCSC': 'C14663'}),
    'R1': ('Device:R', '100k', 'Resistor_SMD:R_0603_1608Metric', 175.26, 111.76, {'1': '3V3', '2': 'M0'}, {'LCSC': 'C25803'}),
    'R2': ('Device:R', '100k', 'Resistor_SMD:R_0603_1608Metric', 193.04, 111.76, {'1': '3V3', '2': 'M1'}, {'LCSC': 'C25803'}),
}


def f(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


items = []
for ref, (lib, val, fpn, X, Y, conn, extra) in PARTS.items():
    body = LIBS[lib]
    su = uid('sym-' + ref)
    pinlist = pins_of(body)
    pin_uuids = ''.join(f'    (pin "{n}" (uuid {uid(ref + "-pin-" + n)}))\n' for n in sorted({p[0] for p in pinlist}))
    props = [('Reference', ref, X + 3.81, Y - 6.35), ('Value', val, X + 3.81, Y + 6.35),
             ('Footprint', fpn, X, Y, True), ('Datasheet', '~', X, Y, True)]
    if lib.startswith('LoRaPlug') or 'PCA' in lib:
        props[0] = ('Reference', ref, X - 10.16, Y - 21.59)
        props[1] = ('Value', val, X - 10.16, Y + 24.13)
    if 'Conn' in lib:
        props[0] = ('Reference', ref, X - 2.54, Y - 7.62)
        props[1] = ('Value', val, X - 2.54, Y + 12.7)
    for k, v in extra.items():
        props.append((k, v, X, Y, True))
    ptxt = ''
    for p in props:
        hide = ' hide' if len(p) > 4 and p[4] else ''
        ptxt += (f'    (property "{p[0]}" "{p[1]}" (at {f(p[2])} {f(p[3])} 0)\n'
                 f'      (effects (font (size 1.27 1.27)){hide}))\n')
    items.append(f'  (symbol (lib_id "{lib}") (at {f(X)} {f(Y)} 0) (unit 1)\n'
                 f'    (in_bom yes) (on_board yes) (dnp no) (uuid {su})\n{ptxt}{pin_uuids}'
                 f'    (instances (project "LoRaPlugRev0" (path "/{ROOT}" (reference "{ref}") (unit 1))))\n  )\n')
    seen = set()
    for num, px, py, ang in pinlist:
        key = (px, py)
        if key in seen:
            continue                        # stacked pins: one wire is enough
        seen.add(key)
        sx, sy = X + px, Y - py               # pin end on the sheet (sheet y is down)
        if num not in conn:
            if lib.startswith('LoRaPlug') and num in ('1', '3', '4', '5', '6', '7'):
                continue                      # no_connect pins
            continue
        n = conn[num]
        out = (ang + 180) % 360               # from the pin end, away from the body
        dx, dy = math.cos(math.radians(out)), -math.sin(math.radians(out))
        ex, ey = sx + 2.54 * dx, sy + 2.54 * dy
        if n is None:
            items.append(f'  (no_connect (at {f(sx)} {f(sy)}) (uuid {uid(ref + num + "nc")}))\n')
            continue
        items.append(f'  (wire (pts (xy {f(sx)} {f(sy)}) (xy {f(ex)} {f(ey)}))\n'
                     f'    (stroke (width 0) (type default)) (uuid {uid(ref + num + "w")}))\n')
        la, just = {0: (0, 'left'), 180: (180, 'right'), 90: (90, 'left'), 270: (270, 'right')}[round(out) % 360]
        items.append(f'  (label "{n}" (at {f(ex)} {f(ey)} {la}) (fields_autoplaced)\n'
                     f'    (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {uid(ref + num + "l")}))\n')

NOTES = [
    (25.4, 25.4, 'LoRaPlug Rev0: E220-900T22S board that solders onto the CHGame Rev0 rear header'),
    (25.4, 30.48, 'Same wiring as Vector Zone Link.h: TX PA2 -> RXD, RX PA3 <- TXD, GPIO1 PC0 -> M0, GPIO2 PC3 -> M1, GPIO3 PA0 <- AUX'),
    (25.4, 147.32, 'R1/R2 hold M0 = M1 = 1 (configuration/sleep mode) until a game drives them, so the radio sleeps in games that ignore it'),
    (25.4, 152.4, 'GPIO4, SDA and SCL pass through unconnected. Antenna: the module IPEX socket; stamp ANT pad 12 is open'),
]
for x, y, t in NOTES:
    items.append(f'  (text "{t}" (at {f(x)} {f(y)} 0)\n    (effects (font (size 1.524 1.524)) (justify left bottom))'
                 f' (uuid {uid("note" + t)}))\n')

libs = ''.join('    ' + LIBS[k].replace('\n', '\n  ') + '\n' for k in sorted(LIBS))
sch = (f'(kicad_sch (version 20230121) (generator eeschema)\n\n  (uuid {ROOT})\n\n  (paper "A4")\n\n'
       f'  (title_block (title "LoRaPlug Rev0") (date "2026-12-31") (rev "1")\n'
       f'    (company "bitb4nger") (comment 1 "E220-900T22S board for the CHGame Rev0 header"))\n\n'
       f'  (lib_symbols\n{libs}  )\n\n' + ''.join(items) +
       '\n  (sheet_instances\n    (path "/" (page "1"))\n  )\n)\n')
open(HERE + 'LoRaPlugRev0.kicad_sch', 'w').write(sch)

# project symbol library, library tables, project file
open(HERE + 'LoRaPlug.kicad_sym', 'w').write(
    '(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n  '
    + E220.replace('LoRaPlug:E220-900T22S', 'E220-900T22S', 1) + '\n  ' + H1.replace('LoRaPlug:CHGame_Rev0_H1', 'CHGame_Rev0_H1', 1) + '\n)\n')
open(HERE + 'sym-lib-table', 'w').write(
    '(sym_lib_table\n  (lib (name "LoRaPlug")(type "KiCad")(uri "${KIPRJMOD}/LoRaPlug.kicad_sym")(options "")(descr "LoRaPlug parts"))\n)\n')
open(HERE + 'fp-lib-table', 'w').write(
    '(fp_lib_table\n  (lib (name "LoRaPlug")(type "KiCad")(uri "${KIPRJMOD}/LoRaPlug.pretty")(options "")(descr "LoRaPlug footprints"))\n)\n')
open(HERE + 'LoRaPlugRev0.kicad_pro', 'w').write('''{
  "board": {"design_settings": {"defaults": {"board_outline_line_width": 0.1}}},
  "meta": {"filename": "LoRaPlugRev0.kicad_pro", "version": 1},
  "net_settings": {"classes": [{"name": "Default", "clearance": 0.2, "track_width": 0.25,
    "via_diameter": 0.6, "via_drill": 0.3, "wire_width": 6, "bus_width": 12,
    "diff_pair_gap": 0.25, "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25,
    "microvia_diameter": 0.3, "microvia_drill": 0.1, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
    "schematic_color": "rgba(0, 0, 0, 0.000)"}], "meta": {"version": 3}},
  "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
  "sheets": [["''' + ROOT + '''", ""]]
}
''')
print('wrote schematic,', len(PARTS), 'symbols')
