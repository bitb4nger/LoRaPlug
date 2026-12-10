import pcbnew, sys, re, collections
b = pcbnew.LoadBoard('/home/claude/loraplug/LoRaPlug.kicad_pcb')
ok = pcbnew.WriteDRCReport(b, '/home/claude/loraplug/drc.rpt', pcbnew.EDA_UNITS_MILLIMETRES, True)
t = open('/home/claude/loraplug/drc.rpt').read()
print(re.findall(r'\*\* Found \d+ [^*]+\*\*', t))
kinds = collections.Counter(re.findall(r'^\[(\w+)\]', t, re.M))
print(kinds)
