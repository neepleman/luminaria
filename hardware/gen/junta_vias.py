"""Une vias de jumper da mesma rede que ficaram encostadas (vira um furo so).

Uso: python junta_vias.py placa.kicad_pcb
"""
import sys

import pcbnew

DIST = pcbnew.FromMM(1.5)

b = pcbnew.LoadBoard(sys.argv[1])
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
trilhas = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T]
removidas = set()
for i, a in enumerate(vias):
    if id(a) in removidas:
        continue
    for v in vias[i + 1:]:
        if id(v) in removidas or v.GetNetCode() != a.GetNetCode():
            continue
        pa, pv = a.GetPosition(), v.GetPosition()
        if (pa - pv).EuclideanNorm() < DIST:
            for t in trilhas:  # o que chegava na via removida passa a chegar na outra
                if t.GetStart() == pv:
                    t.SetStart(pa)
                if t.GetEnd() == pv:
                    t.SetEnd(pa)
            b.Remove(v)
            removidas.add(id(v))
            print(f"  via unida em ({pcbnew.ToMM(pa.x):.2f}, {pcbnew.ToMM(pa.y):.2f})")
pcbnew.SaveBoard(sys.argv[1], b)
