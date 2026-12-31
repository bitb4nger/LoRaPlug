#!/bin/sh
set -e
cd "$(dirname "$0")"
N=LoRaPlugRev0
PY=${PY:-/usr/bin/python3}
$PY build_sch.py; $PY build_pcb.py; $PY drc.py
kicad-cli sch export netlist --format kicadxml -o /tmp/sch.xml $N.kicad_sch >/dev/null; $PY netcheck.py
rm -rf gerbers; mkdir gerbers
kicad-cli pcb export gerbers -l "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --no-x2 -o gerbers/ $N.kicad_pcb >/dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th -o gerbers/ $N.kicad_pcb >/dev/null
kicad-cli sch export pdf -o $N-schematic.pdf $N.kicad_sch >/dev/null
kicad-cli pcb export pdf -l "F.Mask,F.SilkS,Edge.Cuts,Dwgs.User" --black-and-white -o $N-1to1.pdf $N.kicad_pcb >/dev/null
echo "check done"
