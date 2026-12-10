#!/usr/bin/env python3
"""Writes LoRaPlug.kicad_sch (KiCad 7), its symbol library, and the project files.

Every pin gets a short wire and a net label, so the drawing reads as a list of
named connections. Symbol UUIDs are fixed so that build_pcb.py can link the
footprints to them (KiCad's Update PCB from Schematic then matches cleanly).
"""
import math
import re
import uuid

HERE = '/home/claude/loraplug/'
SYM = '/usr/share/kicad/symbols/'
NS = uuid.UUID('6f1d7a52-2c55-4b8e-9a7e-1c0ad1e0b001')


def uid(name):
    return str(uuid.uuid5(NS, name))


ROOT = uid('root')

# ------------------------------------------------------------------ custom symbol
E220 = '''(symbol "LoRaPlug:E220-900T22S" (in_bom yes) (on_board yes)
    (property "Reference" "U" (at -10.16 21.59 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Value" "E220-900T22S" (at -10.16 19.05 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Footprint" "LoRaPlug:E220-900T22S" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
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


LIBS = {
    'Device:R': lib_symbol('Device.kicad_sym', 'R', 'Device'),
    'Device:C': lib_symbol('Device.kicad_sym', 'C', 'Device'),
    'Device:Q_PMOS_GSD': lib_symbol('Device.kicad_sym', 'Q_PMOS_GSD', 'Device'),
    'Interface_Expansion:PCA9536D': lib_symbol('Interface_Expansion.kicad_sym', 'PCA9536D', 'Interface_Expansion'),
    'Connector_Generic_MountingPin:Conn_01x04_MountingPin':
        lib_symbol('Connector_Generic_MountingPin.kicad_sym', 'Conn_01x04_MountingPin', 'Connector_Generic_MountingPin'),
    'LoRaPlug:E220-900T22S': E220,
}


def pins_of(body):
    """(number, x, y, angle) for every pin of a library symbol."""
    return [(m.group(5), float(m.group(1)), float(m.group(2)), float(m.group(3)))
            for m in re.finditer(r'\(pin \w+ \w+ \(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)[^\n]*\n'
                                 r'\s*\(name "([^"]*)"[^\n]*\n\s*\(number "([^"]+)"', body)]


# ------------------------------------------------------------------ parts
# ref: (lib_id, value, footprint, x, y, {pin: net}, extra fields)
PARTS = {
    'U1': ('LoRaPlug:E220-900T22S', 'E220-900T22S', 'LoRaPlug:E220-900T22S', 101.6, 101.6,
           {'20': 'M0', '21': 'M1', '22': 'HOST_TX', '23': 'HOST_RX', '24': 'AUX', '25': 'VMOD',
            '2': 'GND', '12': None}, {'LCSC': 'C970285'}),
    'U2': ('Interface_Expansion:PCA9536D', 'PCA9536D', 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', 165.1, 101.6,
           {'1': 'AUX', '2': 'M1', '3': 'M0', '4': 'GND', '5': 'PWR_EN', '6': 'SCL', '7': 'SDA', '8': 'VIN'},
           {'MPN': 'NXP PCA9536D'}),
    'J1': ('Connector_Generic_MountingPin:Conn_01x04_MountingPin', 'CN3 UART',
           'Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal', 40.64, 76.2,
           {'1': 'GND', '2': 'VIN', '3': 'HOST_TX', '4': 'HOST_RX', 'MP': 'GND'}, {'MPN': 'JST SM04B-SRSS-TB'}),
    'J2': ('Connector_Generic_MountingPin:Conn_01x04_MountingPin', 'CN2 I2C',
           'Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal', 40.64, 116.84,
           {'1': 'GND', '2': None, '3': 'SDA', '4': 'SCL', 'MP': 'GND'}, {'MPN': 'JST SM04B-SRSS-TB'}),
    'Q1': ('Device:Q_PMOS_GSD', 'AO3401A', 'Package_TO_SOT_SMD:SOT-23', 101.6, 50.8,
           {'1': 'PWR_EN', '2': 'VIN', '3': 'VMOD'}, {'LCSC': 'C15127'}),
    'R1': ('Device:R', '10k', 'Resistor_SMD:R_0603_1608Metric', 76.2, 55.88, {'1': 'PWR_EN', '2': 'GND'}, {'LCSC': 'C25804'}),
    'R2': ('Device:R', '10k', 'Resistor_SMD:R_0603_1608Metric', 213.36, 96.52, {'1': 'M0', '2': 'GND'}, {'LCSC': 'C25804'}),
    'R3': ('Device:R', '10k', 'Resistor_SMD:R_0603_1608Metric', 228.6, 96.52, {'1': 'M1', '2': 'GND'}, {'LCSC': 'C25804'}),
    'C1': ('Device:C', '47uF 6.3V', 'Capacitor_SMD:C_1206_3216Metric', 129.54, 55.88, {'1': 'VIN', '2': 'GND'}, {'MPN': '47uF 6.3V X5R 1206'}),
    'C2': ('Device:C', '10uF', 'Capacitor_SMD:C_0805_2012Metric', 144.78, 55.88, {'1': 'VMOD', '2': 'GND'}, {'LCSC': 'C15850'}),
    'C3': ('Device:C', '100nF', 'Capacitor_SMD:C_0603_1608Metric', 160.02, 55.88, {'1': 'VMOD', '2': 'GND'}, {'LCSC': 'C14663'}),
    'C4': ('Device:C', '100nF', 'Capacitor_SMD:C_0603_1608Metric', 175.26, 55.88, {'1': 'GND', '2': 'VIN'}, {'LCSC': 'C14663'}),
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
        props[0] = ('Reference', ref, X - 10.16, Y - 24.13)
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
                 f'    (instances (project "LoRaPlug" (path "/{ROOT}" (reference "{ref}") (unit 1))))\n  )\n')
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
    (25.4, 25.4, 'LoRaPlug v1: E220-900T22S LoRa plugin for the CHGame Rev 1.5'),
    (25.4, 30.48, 'CN3 (UART): 1 GND, 2 3V3, 3 PA2 = CHGame TX -> module RXD, 4 PA3 = CHGame RX <- module TXD'),
    (25.4, 35.56, 'CN2 (I2C, Wire): 1 GND, 2 3V3 (not used here), 3 SDA PC18, 4 SCL PC19. Cables: JST SH 4-pin, pin 1 to pin 1'),
    (25.4, 147.32, 'PCA9536 at 0x41 (fixed). IO0 = AUX (input), IO1 = M1, IO2 = M0, IO3 = radio power, high = OFF'),
    (25.4, 152.4, 'Power-up: R2/R3 hold M0 = M1 = 0 (normal mode); R1 holds the P-FET on, so the radio runs with CN3 alone'),
    (25.4, 157.48, 'Drive M0, M1 and PA2 low before switching the radio off, or it is back-powered through them'),
    (25.4, 162.56, 'Antenna: the module\'s own IPEX socket. The stamp ANT pad (pin 12) is left open'),
]
for x, y, t in NOTES:
    items.append(f'  (text "{t}" (at {f(x)} {f(y)} 0)\n    (effects (font (size 1.524 1.524)) (justify left bottom))'
                 f' (uuid {uid("note" + t)}))\n')

libs = ''.join('    ' + LIBS[k].replace('\n', '\n  ') + '\n' for k in sorted(LIBS))
sch = (f'(kicad_sch (version 20230121) (generator eeschema)\n\n  (uuid {ROOT})\n\n  (paper "A4")\n\n'
       f'  (title_block (title "LoRaPlug") (date "2026-12-09") (rev "1")\n'
       f'    (company "bitb4nger") (comment 1 "E220-900T22S LoRa plugin for CHGame Rev 1.5"))\n\n'
       f'  (lib_symbols\n{libs}  )\n\n' + ''.join(items) +
       '\n  (sheet_instances\n    (path "/" (page "1"))\n  )\n)\n')
open(HERE + 'LoRaPlug.kicad_sch', 'w').write(sch)

# project symbol library, library tables, project file
open(HERE + 'LoRaPlug.kicad_sym', 'w').write(
    '(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n  '
    + E220.replace('LoRaPlug:E220-900T22S', 'E220-900T22S') + '\n)\n')
open(HERE + 'sym-lib-table', 'w').write(
    '(sym_lib_table\n  (lib (name "LoRaPlug")(type "KiCad")(uri "${KIPRJMOD}/LoRaPlug.kicad_sym")(options "")(descr "LoRaPlug parts"))\n)\n')
open(HERE + 'fp-lib-table', 'w').write(
    '(fp_lib_table\n  (lib (name "LoRaPlug")(type "KiCad")(uri "${KIPRJMOD}/LoRaPlug.pretty")(options "")(descr "LoRaPlug footprints"))\n)\n')
open(HERE + 'LoRaPlug.kicad_pro', 'w').write('''{
  "board": {"design_settings": {"defaults": {"board_outline_line_width": 0.1}}},
  "meta": {"filename": "LoRaPlug.kicad_pro", "version": 1},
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
