import pcbnew, sys, re, collections
b = pcbnew.LoadBoard('LoRaPlugRev0.kicad_pcb')
ok = pcbnew.WriteDRCReport(b, 'drc.rpt', pcbnew.EDA_UNITS_MILLIMETRES, True)
t = open('drc.rpt').read()
print(re.findall(r'\*\* Found \d+ [^*]+\*\*', t))
kinds = collections.Counter(re.findall(r'^\[(\w+)\]', t, re.M))
print(kinds)
