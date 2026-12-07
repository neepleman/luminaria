"""Baixa os modelos 3D (STEP) oficiais do KiCad 7 usados nas placas para hardware/lib/3d."""
import os, sys, urllib.request
import pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import BOARDS
HW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DEST = os.path.join(HW, "lib", "3d")
URL = "https://gitlab.com/kicad/libraries/kicad-packages3D/-/raw/7.0.11/"
modelos = set()
for b in BOARDS:
    for c in b["comps"]:
        lib, nome = c["fp"].split(":")
        path = os.path.join(HW, "lib", "luminaria.pretty") if lib == "luminaria" else f"/usr/share/kicad/footprints/{lib}.pretty"
        for m in pcbnew.FootprintLoad(path, nome).Models():
            modelos.add(m.m_Filename.split("}/")[-1].rsplit(".", 1)[0] + ".step")
for m in sorted(modelos):
    alvo = os.path.join(DEST, m)
    if os.path.exists(alvo):
        continue
    os.makedirs(os.path.dirname(alvo), exist_ok=True)
    try:
        urllib.request.urlretrieve(URL + urllib.request.quote(m), alvo)
        print("ok", m, os.path.getsize(alvo) // 1024, "KB")
    except Exception as e:
        print("FALHOU", m, e)
