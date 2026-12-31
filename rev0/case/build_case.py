#!/usr/bin/env python3
"""CHGame Rev0 case v2: clip-together, with room for LoRaPlug Rev0. Reads the original STLs (argv[1]), writes two STLs.
Original coordinates: PCB back face z=0, screen side +z, mm."""
import sys, os, numpy as np, trimesh
from shapely.geometry import box, Polygon, Point
from shapely.ops import unary_union
D = sys.argv[1] + '/'; OUT = os.path.dirname(os.path.abspath(__file__)) + '/'
top = trimesh.load(D + 'Top Case.stl'); bot = trimesh.load(D + 'Bottom Case.stl')
GROW, FLOOR, BASE = .8, -10.2, -11.2        # thicker outside; inside floor; outside of the back
SK, SKIRT, SHELF = -.8, -3.13, -3.23        # skirt inner offset, skirt end, shelf it meets
CL, FT, HOOK, HZ = .15, 1.2, .45, -1.6       # lip gap; clip thickness; hook height; hook centre


def sec(m, z):
    p = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]); q, _ = p.to_2D(to_2D=np.eye(4)); return unary_union(q.polygons_full)
O = Polygon(max(getattr(sec(top, 2.2), 'geoms', [sec(top, 2.2)]), key=lambda g: g.area).exterior)
O = unary_union([O, Polygon(sec(bot, -4.6).exterior if sec(bot, -4.6).geom_type == 'Polygon' else sec(bot, -4.6).convex_hull.exterior)]).convex_hull
o = lambda d: O.buffer(d, quad_segs=24)
def ex(p, z0, z1):
    r = []
    for g in getattr(p, 'geoms', [p]):
        if g.geom_type == 'Polygon' and g.area > 1e-6:
            e = trimesh.creation.extrude_polygon(g, z1 - z0); e.apply_translation([0, 0, z0]); r.append(e)
    return r
def bx(x0, x1, y0, y1, z0, z1): return trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])
def hull(*m): return trimesh.util.concatenate(m).convex_hull
U = lambda l: trimesh.boolean.union(l, engine='manifold')
def S(a, l): return trimesh.boolean.difference([a] + l, engine='manifold')
X0, Y0, X1, Y1 = O.bounds; print('outline', np.round(O.bounds, 2))
FAR = 200

# clips: wall, position along it
CLIPS = [('L', -60), ('R', -68), ('T', 70), ('B', 28), ('B', 50)]
W = 10.0
def band(w, c, half, d0, d1):               # strip between two offsets from the outline, along one straight wall
    lo, hi = c - half, c + half
    return {'L': box(X0 - d1, lo, X0 - d0, hi), 'R': box(X1 + d0, lo, X1 + d1, hi),
            'T': box(lo, Y1 + d0, hi, Y1 + d1), 'B': box(lo, Y0 - d1, hi, Y0 - d0)}[w]
def ridge(w, c, half, d, h, z, zh):         # 45-degree-ish ridge pointing outwards from offset d
    a = ex(band(w, c, half, d - .3, d), z - zh, z + zh)[0]; b = ex(band(w, c, half, d - .3, d + h), z - .12, z + .12)[0]
    return hull(a, b)

SW, USB = (14.5, 32.5), (59.3, 72.7)        # x ranges kept as in the original at the switch and USB
zone = unary_union([box(SW[0], -47, SW[1], -30), box(USB[0], -110, USB[1], -90)])

# ---------------------------------------------------------------- front half
ringout = o(GROW)
cap = hull(*(ex(ringout, 1.0, 3.7) + ex(o(GROW - 1.23), 1.0, 4.93)))
grow = [S(cap, ex(o(-.05), 0, 3.6) + ex(o(-1.6), 3.5, 6))] + ex(ringout.difference(o(-.05)), -1.63, 1.1)
fill = []                                   # close the two old tab pockets
for c in (box(-5, -50.5, 8.5, -35), box(82, -110, 100, -85.5)):
    fill += ex(o(.0).difference(o(SK)).intersection(c), -1.63, 1.7) + ex(o(0).intersection(c), 1.6, 3.6)
skirt = ex(ringout.difference(o(SK)).difference(zone), SKIRT, -1.5)
f = U([top] + grow + fill + skirt)
cut = [ridge(w, c, W / 2 + .6, SK - .02, HOOK - CL + .12, HZ, .82) for w, c in CLIPS]
cut += ex(box(29.5, -47.3, 59.4, Y1 + SK), 1.5, 3.9)                                        # header solder pocket
lead = hull(*(ex(o(SK + .4), SKIRT - .4, SKIRT) + ex(o(SK), SKIRT - .4, SKIRT + .4)))  # lead-in bevel inside the skirt
cut.append(lead)
shape = ex(box(19.9, -42.2, 27.3, FAR), -5, 0) + ex(box(SW[0] + 2, Y1 - .06, SW[1] - 2, FAR), -5, .6) + ex(box(USB[0] + .1, -FAR, USB[1] - .1, Y0 + .06), -6, 2.0)
f = S(f, cut + shape)

# ---------------------------------------------------------------- back half
shell = hull(*(ex(o(GROW - 1.2), BASE, -5) + ex(ringout, BASE + 1.2, -5)))
b = U([S(shell, ex(ringout, SHELF, 0))] + ex(ringout, -5.5, SHELF) + ex(o(SK - CL), -5.5, -.05) + ex(ringout.intersection(zone), -5.5, -1.73))
cut = ex(o(-2.8), FLOOR, 1)
low = trimesh.boolean.intersection([top] + [bx(-5, 100, -100, -30, -1.7, -.02)], engine='manifold')   # corner pads that hold the PCB in the front
pads = [p for p in getattr(sec(top, -1.0).buffer(.15), 'geoms', [])] or [sec(top, -1.0).buffer(.15)]
cut += ex(unary_union(pads).difference(zone.buffer(-.01)).buffer(0), SHELF + .0, 1)
cut += ex(box(16.5, -43.6, 31, FAR), -2.55, 1)                                                 # switch opening
cut += ex(box(59.6, -94.4, 72.5, -90), -5.7, 1) + ex(box(61.2, -FAR, 70.9, -90), -3.6, 1)   # USB pocket and opening
cut += ex(box(30.9, -46, 58.4, -42.6), FLOOR, 1)                                            # header plastic + LoRaPlug edge
cut += ex(box(SW[0] + 2, Y1, SW[1] - 2, FAR), -3.1, 1) + ex(box(USB[0] + .1, -FAR, USB[1] - .1, Y0), -5.2, 1)
clips = []
for w, c in CLIPS:
    d1 = SK - CL                            # clip outer face
    cut += ex(band(w, c, W / 2 + .7, -4.4, d1 + .5), FLOOR, 1)                                # free space round the clip
    cl = ex(band(w, c, W / 2, d1 - FT, d1), FLOOR - .3, -.15)[0]
    foot = hull(ex(band(w, c, W / 2, d1 - FT - .9, d1), FLOOR - .3, FLOOR + .02)[0], ex(band(w, c, W / 2, d1 - FT, d1), FLOOR - .3, FLOOR + .6)[0])
    clips += [cl, foot, ridge(w, c, W / 2 - .5, d1, HOOK, HZ, .62)]
    clips[-1] = clips[-1]
cut += [bx(35, 43, Y0 - 5, Y0 - GROW + 1.3, SHELF - 1.3, 0 + SHELF + .01), bx(40, 48, Y1 + GROW - 1.3, Y1 + 5, SHELF - 1.3, SHELF + .01)]   # pry slots
# stepped supports, standing on the floor
def corner(sx, sy, depth):                  # corner of the cavity, cut off by a 45-degree line `depth` in from the inner wall
    cx, cy = (X0 if sx < 0 else X1) - sx * 13.6, (Y0 if sy < 0 else Y1) - sy * 13.6    # centre of the outline's corner arc
    n = np.array([sx, sy]) / 2 ** .5; t = np.array([-n[1], n[0]]); p = np.array([cx, cy]) + n * (13.6 - 2.8 - depth)
    return o(-2.7).intersection(Polygon([p + t * 40, p - t * 40, p - t * 40 + n * 40, p + t * 40 + n * 40]))
steps = []
steps.append(hull(*(ex(corner(1, -1, 4.6), -1.2, -.05) + ex(corner(1, -1, .2), -5.8, -5.75))))      # battery corner: a shelf with a 45-degree underside
for sx, sy, d in ((-1, -1, 4.6), (1, 1, 3.4)): steps += ex(corner(sx, sy, d), FLOOR - .3, -.05)      # under the CHGame board
LZ = -2.54 - 1.6 - .1                       # under the LoRa board: header plastic + 1.6 mm board + 0.1 mm play
steps += ex(corner(-1, 1, 3.2), FLOOR - .3, LZ) + ex(box(1.4, -74.5, 4.7, -67), FLOOR - .3, LZ)
b = S(b, cut)
keep = ex(unary_union(pads).buffer(.0), SHELF, 1)       # room for the front half's own corner hooks
b = U([b] + [S(q, keep) for q in steps])
H = (57.08, -54.36); con = lambda r0, z0, r1, z1: hull(*(ex(Point(H).buffer(r0, quad_segs=16), z0, z0 + .02) + ex(Point(H).buffer(r1, quad_segs=16), z1 - .02, z1)))
b = U([b] + clips + [con(3.0, FLOOR - .3, 1.75, -2.45)])
b = S(b, [con(1.9, BASE - .02, .85, -6.5), con(.85, -7, .85, -2)])
F180 = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])
def save(n, m, flip=False):
    m = m.copy()
    if flip: m.apply_transform(F180)
    m.apply_translation([-m.bounds[0][0], -m.bounds[0][1], -m.bounds[0][2]]); m.export(OUT + n + '.stl')
    r = trimesh.load(OUT + n + '.stl'); print(n, 'watertight', r.is_watertight, 'bodies', len(r.split()), r.extents.round(2).tolist(), 'cm3', round(r.volume / 1000, 1))
f.export('/tmp/f_place.stl'); b.export('/tmp/b_place.stl')
save('CHGame_Rev0_Front_v2', f, True); save('CHGame_Rev0_Back_LoRa_v2', b)
K = bx(83, 100, -80, -56, -20, 20)          # clip test: one end of each half
tf, tb = (trimesh.boolean.intersection([m, K], engine='manifold') for m in (f, b))
tf.apply_transform(F180); tf.apply_translation(-tf.bounds[0]); tb.apply_translation(-tb.bounds[0]); tb.apply_translation([tf.extents[0] + 6, 0, 0])
t = trimesh.util.concatenate([tf, tb]); t.export(OUT + 'Clip_Test.stl'); print('Clip_Test', tf.is_watertight, tb.is_watertight, t.extents.round(1).tolist())
