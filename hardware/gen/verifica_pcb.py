"""DRC do KiCad + contagem de conexoes faltando. Roda com o Python do KiCad."""
import sys, os, re
import pcbnew
HW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
for nome in sys.argv[1:] or ["base", "ihm"]:
    path = os.path.join(HW, nome, nome + ".kicad_pcb")
    b = pcbnew.LoadBoard(path)
    ds = b.GetDesignSettings()
    out = os.path.join(HW, nome, nome + "-drc.txt")
    pcbnew.WriteDRCReport(b, out, pcbnew.EDA_UNITS_MILLIMETRES, True)
    txt = open(out).read()
    viol = re.search(r"\*\* Found (\d+) DRC violations", txt)
    unc = re.search(r"\*\* Found (\d+) unconnected pads", txt)
    tipos = {}
    for m in re.finditer(r"^\[(\w+)\]", txt, re.M):
        tipos[m.group(1)] = tipos.get(m.group(1), 0) + 1
    print(nome, "violacoes:", viol and viol.group(1), "pads desconectados:", unc and unc.group(1), tipos)
