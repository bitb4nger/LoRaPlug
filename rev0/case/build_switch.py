#!/usr/bin/env python3
"""Power switch cap v2. Fits the stock Rev0 case and case v2. Original coordinates, mm."""
import os, numpy as np, trimesh
bx = lambda x0, x1, y0, y1, z0, z1: trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])
Zb, Zt = -2.35, -.12
roof = bx(17.9, 27.7, -47.0, -42.05, Zb, -1.62)             # slides on the switch; ends open, so nothing hits the solder tabs
rim = bx(17.9, 27.7, -42.4, -42.05, Zb, -1.3)
neck = bx(21.1, 24.5, -42.4, -40.3, Zb, Zt)                 # 3.4 mm wide in a 6 mm opening
head = bx(20.2, 25.4, -40.5, -38.9, Zb, Zt)                 # thumb grip, outside the case wall
m = trimesh.boolean.union([roof, rim, neck, head], engine='manifold')
cut = [bx(22.0, 23.6, -42.5, -40.75, -1.62, 1)]             # the switch's lever
for x in (21.2, 22.8, 24.4):                                # grip grooves
    g = trimesh.creation.cylinder(radius=.45, height=6, sections=4); g.apply_translation([x, -38.8, -1.2]); cut.append(g)
m = trimesh.boolean.difference([m] + cut, engine='manifold')
if __name__ == '__main__':
    m.export('/tmp/cap_place.stl'); q = m.copy(); q.apply_translation(-q.bounds[0]); q.export(os.path.dirname(os.path.abspath(__file__)) + '/Power_Switch_v2.stl')
    print('cap', m.is_watertight, len(m.split()), q.extents.round(2))
