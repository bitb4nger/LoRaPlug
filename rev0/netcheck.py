import xml.etree.ElementTree as ET, pcbnew, collections, sys
t = ET.parse('/tmp/sch.xml').getroot()
sch = collections.defaultdict(set)
for n in t.find('nets'):
    name = n.get('name').lstrip('/')
    if name.startswith('unconnected'):
        continue
    for node in n.findall('node'):
        sch[name].add((node.get('ref'), node.get('pin')))
b = pcbnew.LoadBoard('LoRaPlugRev0.kicad_pcb')
pcb = collections.defaultdict(set)
links = 0
for fp in b.GetFootprints():
    links += fp.GetPath().AsString() != ''
    for p in fp.Pads():
        if p.GetNetname():
            pcb[p.GetNetname()].add((fp.GetReference(), p.GetNumber()))
bad = [k for k in set(sch) | set(pcb) if sch.get(k) != pcb.get(k)]
print('netlist:', 'MATCH' if not bad else 'MISMATCH ' + str(bad), f'({len(sch)} nets, {links} footprints linked to symbols)')
sys.exit(1 if bad else 0)
