#!/bin/sh
# Rebuild everything from the scripts and check it.
set -e
cd "$(dirname "$0")"
python3 build_sch.py
python3 build_pcb.py
python3 drc.py
kicad-cli sch export netlist --format kicadxml -o /tmp/sch.xml LoRaPlug.kicad_sch >/dev/null
python3 netcheck.py
rm -rf gerbers && mkdir gerbers
kicad-cli pcb export gerbers -l "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --no-x2 --use-drill-file-origin -o gerbers/ LoRaPlug.kicad_pcb >/dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th -o gerbers/ LoRaPlug.kicad_pcb >/dev/null
kicad-cli sch export pdf -o LoRaPlug-schematic.pdf LoRaPlug.kicad_sch >/dev/null
kicad-cli pcb export pdf -l "F.Paste,F.SilkS,Edge.Cuts,Dwgs.User" --black-and-white -o LoRaPlug-footprint-check-1to1.pdf LoRaPlug.kicad_pcb >/dev/null
echo "check done"
