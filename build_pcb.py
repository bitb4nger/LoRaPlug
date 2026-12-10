#!/usr/bin/env python3
"""Builds LoRaPlug.kicad_pcb: an E220-900T22S plugin for the CHGame Rev 1.5.

Local coordinates in mm, origin at the module's centre, y down (KiCad's).
Run: python3 build_pcb.py [--pads]
"""
import sys
import pcbnew

O = (100.0, 100.0)            # local (0,0) on the KiCad sheet
KL = '/usr/share/kicad/footprints/'
HERE = '/home/claude/loraplug/'

# Board outline: 22 x 34 mm. Connector mouths flush with the top edge.
BX0, BX1, BY0, BY1 = -11.0, 11.0, -20.6, 14.0


def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(O[0] + x), pcbnew.FromMM(O[1] + y))


board = pcbnew.CreateEmptyBoard()
board.SetCopperLayerCount(2)
ds = board.GetDesignSettings()
ds.m_TrackMinWidth = pcbnew.FromMM(0.2)
ds.m_MinClearance = pcbnew.FromMM(0.2)
ds.m_ViasMinSize = pcbnew.FromMM(0.6)
ds.m_MinThroughDrill = pcbnew.FromMM(0.3)
ds.m_CopperEdgeClearance = pcbnew.FromMM(0.3)
ds.m_HoleClearance = pcbnew.FromMM(0.25)
ds.m_HoleToHoleMin = pcbnew.FromMM(0.25)
ds.m_SolderMaskExpansion = pcbnew.FromMM(0.05)
ds.m_SolderMaskMinWidth = pcbnew.FromMM(0.1)
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(pcbnew.FromMM(0.2))
nc.SetTrackWidth(pcbnew.FromMM(0.25))
nc.SetViaDiameter(pcbnew.FromMM(0.6))
nc.SetViaDrill(pcbnew.FromMM(0.3))

# ------------------------------------------------------------------ nets
NETS = ['GND', 'VIN', 'VMOD', 'HOST_TX', 'HOST_RX', 'SDA', 'SCL',
        'M0', 'M1', 'AUX', 'PWR_EN', 'M0_JP', 'M1_JP']
net = {}
for n in NETS:
    ni = pcbnew.NETINFO_ITEM(board, n)
    board.Add(ni)
    net[n] = ni

# ------------------------------------------------------------------ parts
# ref: (lib, footprint, x, y, rot, back, value, {pad: net})
GNDPADS = {str(p): 'GND' for p in (2, 8, 11, 13, 14, 15, 16, 19, 26)}
# PCA9536 IO map (chosen for the layout): IO0 = AUX (in), IO1 = M1, IO2 = M0, IO3 = PWR_EN
PARTS = {
    'U1': ('LoRaPlug', 'E220-900T22S', 0, 0, 0, False, 'E220-900T22S',
           dict(GNDPADS, **{'20': 'M0', '21': 'M1', '22': 'HOST_TX', '23': 'HOST_RX',
                            '24': 'AUX', '25': 'VMOD'})),
    # CN2 on the CHGame: 1 GND, 2 3V3 (not used here), 3 SDA, 4 SCL
    'J2': ('Connector_JST', 'JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal', -5.5, -17.45, 180, False,
           'CN2 I2C', {'1': 'GND', '3': 'SDA', '4': 'SCL', 'MP': 'GND'}),
    # CN3 on the CHGame: 1 GND, 2 3V3, 3 PA2 (CHGame TX), 4 PA3 (CHGame RX)
    'J1': ('Connector_JST', 'JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal', 5.0, -17.45, 180, False,
           'CN3 UART', {'1': 'GND', '2': 'VIN', '3': 'HOST_TX', '4': 'HOST_RX', 'MP': 'GND'}),
    # Back side, under the module
    'U2': ('Package_SO', 'SOIC-8_3.9x4.9mm_P1.27mm', 1.0, -6.555, 180, True, 'PCA9536D',
           {'1': 'AUX', '2': 'M1', '3': 'M0', '4': 'GND', '5': 'PWR_EN', '6': 'SCL', '7': 'SDA', '8': 'VIN'}),
    'Q1': ('Package_TO_SOT_SMD', 'SOT-23', 5.7, -11.9, 0, True, 'AO3401A',
           {'1': 'PWR_EN', '2': 'VIN', '3': 'VMOD'}),
    'R1': ('Resistor_SMD', 'R_0603_1608Metric', 1.0, -3.0, 0, True, '10k', {'1': 'PWR_EN', '2': 'GND'}),
    'R2': ('Resistor_SMD', 'R_0603_1608Metric', 6.7, -4.0, 0, True, '10k', {'1': 'M0', '2': 'GND'}),
    'R3': ('Resistor_SMD', 'R_0603_1608Metric', 6.7, -7.19, 0, True, '10k', {'1': 'M1', '2': 'GND'}),
    'C1': ('Capacitor_SMD', 'C_1206_3216Metric', 2.5, -11.6, 90, True, '47uF 6.3V', {'1': 'VIN', '2': 'GND'}),
    'C2': ('Capacitor_SMD', 'C_0805_2012Metric', 8.9, -12.3, 90, True, '10uF', {'1': 'VMOD', '2': 'GND'}),
    'C3': ('Capacitor_SMD', 'C_0603_1608Metric', 7.9, -9.4, 0, True, '100nF', {'1': 'VMOD', '2': 'GND'}),
    'C4': ('Capacitor_SMD', 'C_0603_1608Metric', -1.475, -10.8, 90, True, '100nF', {'1': 'GND', '2': 'VIN'}),
}


def load(lib, name):
    path = HERE + 'LoRaPlug.pretty' if lib == 'LoRaPlug' else KL + lib + '.pretty'
    fp = pcbnew.FootprintLoad(path, name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


import uuid as _uuid
_NS = _uuid.UUID('6f1d7a52-2c55-4b8e-9a7e-1c0ad1e0b001')

fps = {}
for ref, (lib, name, x, y, rot, back, val, pads) in PARTS.items():
    fp = load(lib, name)
    fp.SetReference(ref)
    fp.SetValue(val)
    board.Add(fp)
    fp.SetPosition(P(x, y))
    fp.SetOrientationDegrees(rot)
    if back:
        fp.Flip(P(x, y), False)
    fp.SetPath(pcbnew.KIID_PATH('/' + str(_uuid.uuid5(_NS, 'sym-' + ref))))
    fp.SetProperty('Sheetname', '')
    fp.SetProperty('Sheetfile', 'LoRaPlug.kicad_sch')
    for pad in fp.Pads():
        n = pads.get(pad.GetNumber())
        if n:
            pad.SetNet(net[n])
    fps[ref] = fp


def pad(ref, num, idx=0):
    ps = [p for p in fps[ref].Pads() if p.GetNumber() == num]
    q = ps[idx].GetPosition()
    return (round(pcbnew.ToMM(q.x) - O[0], 3), round(pcbnew.ToMM(q.y) - O[1], 3))


if '--pads' in sys.argv:
    for ref, fp in fps.items():
        print(ref, 'back' if fp.IsFlipped() else 'top',
              ' '.join(f"{p.GetNumber()}:{pad(ref, p.GetNumber())}" for p in fp.Pads()
                       if p.GetNumber() and p.GetNet().GetNetname()))
    sys.exit()


# ------------------------------------------------------------------ routing
F, B = pcbnew.F_Cu, pcbnew.B_Cu
SIG, PWR = 0.25, 0.4


def track(netname, layer, pts, w=SIG):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(x0, y0))
        t.SetEnd(P(x1, y1))
        t.SetWidth(pcbnew.FromMM(w))
        t.SetLayer(layer)
        t.SetNet(net[netname])
        board.Add(t)


def via(netname, x, y):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(P(x, y))
    v.SetWidth(pcbnew.FromMM(0.6))
    v.SetDrill(pcbnew.FromMM(0.3))
    v.SetLayerPair(F, B)
    v.SetNet(net[netname])
    board.Add(v)


# UART, top layer: J1 -> down the right-hand channel outside the module's pads
track('HOST_TX', F, [(4.5, -15.45), (4.5, -13.45), (9.95, -13.45), (9.95, -5.92), (8.0, -5.92)])
track('HOST_RX', F, [(3.5, -15.45), (3.5, -12.85), (9.35, -12.85), (9.35, -7.19), (8.0, -7.19)])

# I2C: J2 -> vias -> back layer -> U2's left column
via('SDA', -6.0, -14.2)
via('SCL', -7.0, -14.2)
track('SDA', F, [(-6.0, -15.45), (-6.0, -14.2)])
track('SCL', F, [(-7.0, -15.45), (-7.0, -14.2)])
track('SDA', B, [(-6.0, -14.2), (-6.0, -7.19), (-1.475, -7.19)])
track('SCL', B, [(-7.0, -14.2), (-7.0, -5.92), (-1.475, -5.92)])

# VIN: J1 pin 2 -> via -> Q1 source, C1, C4, U2 VDD
via('VIN', 5.5, -14.2)
track('VIN', F, [(5.5, -15.45), (5.5, -14.2)], PWR)
track('VIN', B, [(5.5, -14.2), (4.762, -12.85)], PWR)
track('VIN', B, [(4.762, -12.85), (3.6, -13.075), (2.5, -13.075)], PWR)
track('VIN', B, [(2.5, -13.075), (-3.0, -13.075), (-3.0, -10.025), (-1.475, -10.025), (-1.475, -8.46)])

# PWR_EN: U2 IO3 -> R1 pull-down; and under the IC body up to Q1's gate
track('PWR_EN', B, [(-1.475, -4.65), (0.175, -4.65), (0.175, -3.0)])
track('PWR_EN', B, [(0.175, -4.65), (1.0, -4.65), (1.0, -11.2), (4.762, -11.2), (4.762, -10.95)])

# VMOD: Q1 drain -> C2, C3 -> via -> module pin 25
track('VMOD', B, [(6.638, -11.9), (7.6, -12.6), (8.9, -13.25)], PWR)
track('VMOD', B, [(6.638, -11.9), (6.9, -10.3), (7.125, -9.4), (6.2, -9.4)], PWR)
via('VMOD', 6.2, -9.4)
track('VMOD', F, [(6.2, -9.4), (6.6, -9.73), (8.0, -9.73)], PWR)

# AUX, M1, M0: U2 right column -> vias -> top layer under the module -> pins 24, 21, 20
for n, y in (('AUX', -8.46), ('M1', -7.19), ('M0', -5.92)):
    track(n, B, [(3.475, y), (4.9, y)])
    via(n, 4.9, y)
track('M1', B, [(4.9, -7.19), (5.875, -7.19)])
track('M0', B, [(4.9, -5.92), (5.875, -4.95), (5.875, -4.0)])
track('AUX', F, [(4.9, -8.46), (8.0, -8.46)])
track('M1', F, [(4.9, -7.19), (6.2, -7.19), (6.2, -4.65), (8.0, -4.65)])
track('M0', F, [(4.9, -5.92), (5.6, -5.92), (5.6, -3.38), (8.0, -3.38)])

# GND: connector pins down to both pours, plus stitching
via('GND', 6.5, -14.2)
track('GND', F, [(6.5, -15.45), (6.5, -14.2)], PWR)
via('GND', -4.0, -14.2)
track('GND', F, [(-4.0, -15.45), (-4.0, -14.2)], PWR)
for x, y in [(-9.6, -13.0), (-9.6, -6.0), (-9.6, 0.0), (-9.6, 6.0), (-9.6, 12.6),
             (10.2, -1.0), (10.2, 4.0), (10.2, 8.0), (10.2, 12.6),
             (-4.0, 2.0), (0.0, 2.0), (4.0, 2.0), (-4.0, 8.0), (0.0, 8.0), (4.0, 8.0),
             (-4.5, -4.0), (3.475, -3.6), (0.0, -18.0), (-0.2, -11.8)]:
    via('GND', x, y)

# ------------------------------------------------------------------ outline
def seg(layer, a, b, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a)); s.SetEnd(P(*b))
    s.SetLayer(layer); s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)


R = 1.0   # corner radius
def arc(c, a0):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(P(*c))
    import math
    s.SetStart(P(c[0] + R * math.cos(math.radians(a0)), c[1] + R * math.sin(math.radians(a0))))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1))
    board.Add(s)

E = pcbnew.Edge_Cuts
seg(E, (BX0 + R, BY0), (BX1 - R, BY0)); seg(E, (BX1, BY0 + R), (BX1, BY1 - R))
seg(E, (BX1 - R, BY1), (BX0 + R, BY1)); seg(E, (BX0, BY1 - R), (BX0, BY0 + R))
arc((BX1 - R, BY0 + R), 270); arc((BX1 - R, BY1 - R), 0)
arc((BX0 + R, BY1 - R), 90); arc((BX0 + R, BY0 + R), 180)

# ------------------------------------------------------------------ pours
def zone(layer):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net['GND'])
    z.SetLocalClearance(pcbnew.FromMM(0.25))
    z.SetMinThickness(pcbnew.FromMM(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.25))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.3))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline()
    o.NewOutline()
    for x, y in [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]:
        o.Append(P(x, y))
    board.Add(z)
zone(F); zone(B)

# ------------------------------------------------------------------ text
def text(s, x, y, layer=pcbnew.F_SilkS, size=0.8, rot=0, mirror=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(0.15))
    t.SetTextAngleDegrees(rot)
    if mirror:
        t.SetMirrored(True)
    board.Add(t)

text('LoRaPlug v1', 0, 7.0, size=1.0)
text('for CHGame Rev1.5', 0, 8.8, size=0.8)
BS = pcbnew.B_SilkS
text('LoRaPlug v1', 0, 1.0, BS, 1.0, mirror=True)
text('CN2 I2C', -5.5, -16.4, BS, 0.8, mirror=True)
text('CN3 UART', 5.0, -16.4, BS, 0.8, mirror=True)
text('PCA9536 @0x41', 0, 4.4, BS, 0.8, mirror=True)
text('IO0 AUX  IO1 M1', 0, 5.6, BS, 0.8, mirror=True)
text('IO2 M0  IO3 OFF', 0, 6.8, BS, 0.8, mirror=True)
text('ANT: module IPEX', 0, 10.5, BS, 0.8, mirror=True)

# 10 mm scale bar for the 1:1 paper check (drawing layer only, not fabricated)
D = pcbnew.Dwgs_User
seg(D, (BX0, BY1 + 3), (BX0 + 10, BY1 + 3), 0.2)
seg(D, (BX0, BY1 + 2.3), (BX0, BY1 + 3.7), 0.2); seg(D, (BX0 + 10, BY1 + 2.3), (BX0 + 10, BY1 + 3.7), 0.2)
text('<- 10 mm: check this measures 10 mm', BX0 + 25, BY1 + 3, D, 1.0)
board.GetTitleBlock().SetTitle('LoRaPlug v1')

# Refs on the back: keep them readable and off the pads
for ref, fp in fps.items():
    fp.Reference().SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
    fp.Reference().SetTextThickness(pcbnew.FromMM(0.15))
    fp.Value().SetVisible(False)
for ref, xy in {'U2': (1.0, -6.555), 'C2': (9.7, -15.1), 'C3': (8.0, -8.3), 'C1': (2.5, -15.0),
                'Q1': (7.6, -14.9), 'C4': (-1.475, -13.9), 'R1': (1.0, -1.7), 'R2': (6.7, -2.7),
                'R3': (9.8, -6.6), 'U1': (0, -3.0)}.items():
    fps[ref].Reference().SetPosition(P(*xy))
for ref in ('J1', 'J2'):
    fps[ref].Reference().SetVisible(False)
fps['U2'].Reference().SetTextAngleDegrees(90)

# Keep the pour off the module's unused stamp ANT pad (pin 12): the antenna is on the IPEX
for layer in (F, B):
    k = pcbnew.ZONE(board)
    k.SetIsRuleArea(True)
    k.SetDoNotAllowCopperPour(True)
    k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(True); k.SetDoNotAllowPads(False)
    k.SetDoNotAllowFootprints(False)
    k.SetLayer(layer)
    o = k.Outline(); o.NewOutline()
    for x, y in [(-10.0, 9.75), (-6.6, 9.75), (-6.6, 10.9), (-10.0, 10.9)]:
        o.Append(P(x, y))
    board.Add(k)

out = HERE + 'LoRaPlug.kicad_pcb'
board.Save(out)
# Fill the pours on a freshly loaded copy (filling the in-memory board crashes KiCad 7's Python)
b2 = pcbnew.LoadBoard(out)
pcbnew.ZONE_FILLER(b2).Fill(b2.Zones())
b2.Save(out)
print('saved', out)
