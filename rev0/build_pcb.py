#!/usr/bin/env python3
"""Builds LoRaPlugRev0.kicad_pcb: an E220-900T22S board for the CHGame Rev0 rear header.

Local coordinates in mm, seen from the REAR of the CHGame with the header along the top.
Origin = the header's GND pin (power-switch end). x right, y down.
"""
import math, os, uuid
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
KL = '/usr/share/kicad/footprints/'
NAME = 'LoRaPlugRev0'
O = (130.0, 90.0)
mm = pcbnew.FromMM
F, B, E = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.Edge_Cuts
FS, BS = pcbnew.F_SilkS, pcbnew.B_SilkS
MX, MY = 18.8, 22.5                      # radio module centre
LX0, LX1, LY1 = 10.05, 28.0, 36.0          # leg: left, right, bottom
AX0, AY0, AY1 = -24.5, -1.0, 5.6         # arm: left, top at the header, bottom
TOP2 = 0.0                               # top edge past the header, clear of the case wall
RC = 9.0                                 # big corner, follows the CHGame's corner


SHIFT = 1.0                              # the whole leg moved right after measuring the real board (2026-12-31)


def P(x, y): return pcbnew.VECTOR2I(mm(O[0] + x + (SHIFT if x > 8.5 else 0)), mm(O[1] + y))


board = pcbnew.CreateEmptyBoard()
board.SetCopperLayerCount(2)
ds = board.GetDesignSettings()
for k, v in dict(m_TrackMinWidth=.2, m_MinClearance=.2, m_ViasMinSize=.6, m_MinThroughDrill=.3, m_CopperEdgeClearance=.25,
                 m_HoleClearance=.25, m_HoleToHoleMin=.25, m_SolderMaskExpansion=.05, m_SolderMaskMinWidth=.1).items():
    setattr(ds, k, mm(v))
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(mm(.2)); nc.SetTrackWidth(mm(.25)); nc.SetViaDiameter(mm(.6)); nc.SetViaDrill(mm(.3))

net = {}
for n in ['GND', '3V3', 'HOST_TX', 'HOST_RX', 'M0', 'M1', 'AUX']:
    net[n] = pcbnew.NETINFO_ITEM(board, n); board.Add(net[n])

PARTS = {   # ref: lib, footprint, x, y, rot, value, {pad: net}
    'H1': ('LoRaPlug', 'CHGame_Rev0_H1', 0, 0, 0, 'CHGame Rev0 header',
           {'3': 'HOST_RX', '4': 'HOST_TX', '6': 'AUX', '7': 'M1', '8': 'M0', '9': '3V3', '10': 'GND'}),
    'U1': ('LoRaPlug', 'E220-900T22S_Slim', MX, MY, 0, 'E220-900T22S',
           dict({str(p): 'GND' for p in (2, 8, 11, 13, 14, 15, 16, 19, 26)},
                **{'20': 'M0', '21': 'M1', '22': 'HOST_TX', '23': 'HOST_RX', '24': 'AUX', '25': '3V3'})),
    'C1': ('Capacitor_SMD', 'C_1206_3216Metric', 11.9, 3.7, 270, '47uF 6.3V', {'1': '3V3', '2': 'GND'}),
    'C2': ('Capacitor_SMD', 'C_0805_2012Metric', 14.6, 3.2, 270, '10uF', {'1': '3V3', '2': 'GND'}),
    'C3': ('Capacitor_SMD', 'C_0603_1608Metric', 19.6, 3.0, 270, '100nF', {'1': '3V3', '2': 'GND'}),
    'R1': ('Resistor_SMD', 'R_0603_1608Metric', 18.4, 6.3, 0, '100k', {'1': '3V3', '2': 'M0'}),
    'R2': ('Resistor_SMD', 'R_0603_1608Metric', 18.4, 8.1, 0, '100k', {'1': '3V3', '2': 'M1'}),
}
NS = uuid.UUID('6f1d7a52-2c55-4b8e-9a7e-1c0ad1e0b0a0')
fps = {}
for ref, (lib, name, x, y, rot, val, pads) in PARTS.items():
    fp = pcbnew.FootprintLoad(HERE + 'LoRaPlug.pretty' if lib == 'LoRaPlug' else KL + lib + '.pretty', name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name)); fp.SetReference(ref); fp.SetValue(val)
    board.Add(fp); fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
    fp.SetPath(pcbnew.KIID_PATH('/' + str(uuid.uuid5(NS, 'sym-' + ref))))
    fp.SetProperty('Sheetname', ''); fp.SetProperty('Sheetfile', NAME + '.kicad_sch')
    for p in fp.Pads():
        if p.GetNumber() in pads: p.SetNet(net[pads[p.GetNumber()]])
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(.8), mm(.8))); fp.Reference().SetTextThickness(mm(.15))
    fps[ref] = fp


def track(n, layer, pts, w=.25):
    for a, b in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board); t.SetStart(P(*a)); t.SetEnd(P(*b)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(net[n]); board.Add(t)


def via(n, x, y):
    v = pcbnew.PCB_VIA(board); v.SetPosition(P(x, y)); v.SetWidth(mm(.6)); v.SetDrill(mm(.3)); v.SetLayerPair(F, B); v.SetNet(net[n]); board.Add(v)


for p in fps['U1'].Pads():
    if p.GetNumber() == '2': p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)   # only room for one thermal spoke

# Signals: down from each pin on top, along the arm on the back, then up to the radio's pads
ypad = lambda p: MY - 11.0 + 1.27 * (26 - p)
for n, pinx, lane, col, p in [('AUX', -10.16, 2.20, 23.60, 24), ('HOST_RX', -17.78, 2.87, 22.93, 23),
                              ('HOST_TX', -15.24, 3.54, 22.26, 22), ('M1', -7.62, 4.21, 21.59, 21), ('M0', -5.08, 4.88, 20.92, 20)]:
    c = .8
    track(n, F, [(pinx, 0), (pinx, lane)]); via(n, pinx, lane)
    track(n, B, [(pinx, lane), (col - c, lane), (col, lane + c), (col, ypad(p) - c), (col + c, ypad(p)), (25.0, ypad(p))])
    via(n, 25.0, ypad(p)); track(n, F, [(25.0, ypad(p)), (MX + 8, ypad(p))])
# Pull-ups
via('M0', 20.92, 6.3); track('M0', F, [(19.225, 6.3), (20.92, 6.3)])
via('M1', 21.59, 8.1); track('M1', F, [(19.225, 8.1), (21.59, 8.1)])
# 3.3 V: wide on top all the way, past the capacitors to pad 25
W = .8
track('3V3', F, [(-2.54, 0), (-2.54, 1.4), (-1.715, 2.225), (19.6, 2.225), (21.6, 2.225), (23.6, 4.225), (23.6, ypad(25) - .8), (24.4, ypad(25)), (MX + 8, ypad(25))], W)
track('3V3', F, [(17.0, 2.225), (17.0, 8.1), (17.575, 8.1)], .3); track('3V3', F, [(17.0, 6.3), (17.575, 6.3)], .3)
# Ground stitching
for x, y in [(1.9, .9), (4, .9), (8, .9), (12.8, .9), (17, .8), (-21.5, 4.6), (-21.5, 2.4), (-12.7, 4.8), (13.0, 6.6), (11.9, 8.3), (14.8, 7.4),
             (26.4, 6.0), (26.4, 8.2), (13.0, 8.9), (13, 12), (13, 17), (13, 22), (13, 27), (13, 31), (18, 12), (18, 17), (18, 22), (18, 27), (18, 31),
             (24, 23), (24, 27), (24, 31), (27.3, 23.6), (27.3, 27), (27.3, 30), (10.8, 23.6), (10.8, 27), (10.8, 30), (12, 35.3), (18.8, 35.3), (25.6, 35.3)]:
    via('GND', x, y)


# Outline
def seg(layer, a, b, w=.1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetLayer(layer); s.SetWidth(mm(w)); board.Add(s)


def arc(c, r, a0, a1, layer=E, w=.1):      # degrees, y down; start -> end through the middle
    q = lambda a: P(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(q(a0), q((a0 + a1) / 2), q(a1)); s.SetLayer(layer); s.SetWidth(mm(w)); board.Add(s)


R = 1.0
seg(E, (AX0 + R, AY0), (1.7, AY0)); seg(E, (1.7, AY0), (2.7, TOP2)); seg(E, (2.7, TOP2), (LX1 - RC, TOP2))
arc((LX1 - RC, TOP2 + RC), RC, -90, 0)
seg(E, (LX1, TOP2 + RC), (LX1, LY1 - R)); arc((LX1 - R, LY1 - R), R, 0, 90)
seg(E, (LX1 - R, LY1), (LX0 + R, LY1)); arc((LX0 + R, LY1 - R), R, 90, 180)
seg(E, (LX0, LY1 - R), (LX0, AY1 + R)); arc((LX0 - R, AY1 + R), R, 0, -90)     # inside corner, rounded for strength
seg(E, (LX0 - R, AY1), (AX0 + R, AY1)); arc((AX0 + R, AY1 - R), R, 90, 180)
seg(E, (AX0, AY1 - R), (AX0, AY0 + R)); arc((AX0 + R, AY0 + R), R, 180, 270)

for layer in (F, B):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(net['GND']); z.SetLocalClearance(mm(.25)); z.SetMinThickness(mm(.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(.35))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline(); o.NewOutline()
    for x, y in [(AX0, AY0), (LX1, AY0), (LX1, LY1), (LX0, LY1), (LX0, AY1), (AX0, AY1)]: o.Append(P(x, y))
    board.Add(z)
    k = pcbnew.ZONE(board); k.SetIsRuleArea(True); k.SetDoNotAllowCopperPour(True); k.SetDoNotAllowVias(True)
    k.SetDoNotAllowTracks(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); k.SetLayer(layer)
    o = k.Outline(); o.NewOutline()
    for x, y in [(-9.2, 9.75), (-6.6, 9.75), (-6.6, 10.9), (-9.2, 10.9)]: o.Append(P(MX + x, MY + y))
    board.Add(k)


def text(s, x, y, layer=FS, size=.8, rot=0):
    t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer); t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(.15 if size < 1.2 else .2)); t.SetTextAngleDegrees(rot); t.SetMirrored(layer == BS); board.Add(t)


LAB = ['GND', '3V3', 'IO1', 'IO2', 'IO3', 'IO4', 'TX', 'RX', 'SDA', 'SCL']
for i, s in enumerate(LAB):
    text(s, -2.54 * i + (.9 if i == 0 else 0), 4.0 if i not in (0, 1) else 3.6, FS, .8); text(s, -2.54 * i, 1.85, BS, .8)
text('LoRaPlug Rev0 v1', MX, MY + 5.0, FS, 1.0)
text('ANTENNA ON', MX, MY + 7.0); text('BEFORE POWER', MX, MY + 8.4)
text('THIS SIDE', MX - 2.5, 26.0, BS, 1.3); text('TO CHGAME', MX - 2.5, 28.2, BS, 1.3); text('LoRaPlug Rev0 v1', MX, 32.0, BS, 1.0)
for ref, (x, y) in {'H1': (-24, 3), 'U1': (MX, MY + 1), 'C1': (11.9, 6.6), 'C2': (14.6, 5.6), 'C3': (21.3, 4.2), 'R1': (15.4, 7.2), 'R2': (15.4, 8.6)}.items():
    fps[ref].Reference().SetPosition(P(x, y)); fps[ref].Reference().SetTextAngleDegrees(0)
fps['H1'].Reference().SetVisible(False)

# 10 mm bar for the 1:1 paper check, and a dotted guess of the CHGame parts to stay clear of (not fabricated)
D = pcbnew.Dwgs_User
seg(D, (-24, 14), (-14, 14), .2); seg(D, (-24, 13.3), (-24, 14.7), .2); seg(D, (-14, 13.3), (-14, 14.7), .2)
text('10 mm: check with a ruler', -3.5, 14, D, 1.0)
board.GetTitleBlock().SetTitle('LoRaPlug Rev0 v1')
out = HERE + NAME + '.kicad_pcb'
board.Save(out)
b2 = pcbnew.LoadBoard(out); pcbnew.ZONE_FILLER(b2).Fill(b2.Zones()); b2.Save(out)
print('saved', out)
