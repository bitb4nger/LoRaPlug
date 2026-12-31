"""Writes LoRaPlugRev0-fit-dummy.stl, a printable stand-in for the board and radio. Needs trimesh, shapely, manifold3d."""
import trimesh, numpy as np, math, re
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union
def arc(c,r,a,b,n=24): return [(c[0]+r*math.cos(math.radians(t)),c[1]+r*math.sin(math.radians(t))) for t in np.linspace(a,b,n)]
X0,X1,Y1,AX,AY,AB=11.05,29.0,36.0,-24.5,-1.0,5.6   # same numbers as build_pcb.py
p=arc((AX+1,AY+1),1,180,270)+[(1.7,AY),(2.7,0)]+arc((X1-9,9),9,-90,0,48)+arc((X1-1,Y1-1),1,0,90)+arc((X0+1,Y1-1),1,90,180)+arc((X0-1,AB+1),1,0,-90)+arc((AX+1,AB-1),1,90,180)
o=Polygon(p); assert o.is_valid
W=1.2
n=unary_union([unary_union([box(-2.54*i-W/2,-2,-2.54*i+W/2,0),Point(-2.54*i,0).buffer(W/2)]) for i in range(10)])
f=lambda g:Polygon([(x,-y) for x,y in g.exterior.coords])
plate=trimesh.creation.extrude_polygon(f(o.difference(n)),1.6)
radio=trimesh.creation.box(bounds=[[11.8,-35.5,1.2],[27.8,-9.5,4.6]])
m=trimesh.boolean.union([plate,radio],engine='manifold')
m.export('LoRaPlugRev0-fit-dummy.stl')
print(m.is_watertight,len(m.split()),m.extents.round(2),'area',round(o.area,1))
