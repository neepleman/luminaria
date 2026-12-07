"""Aponta os modelos 3D da placa para os STEP locais (hardware/lib/3d).

Assim o visualizador 3D do KiCad e a exportacao STEP funcionam sem a
biblioteca 3D oficial instalada. Uso: python3 modelos3d.py placa.kicad_pcb ...
"""
import re
import sys

PADRAO = re.compile(r'\(model "\$\{KICAD[67]_3DMODEL_DIR\}/([^"]+?)\.(?:wrl|step)"')


def corrige(path):
    s = open(path).read()
    novo = PADRAO.sub(r'(model "${KIPRJMOD}/../lib/3d/\1.step"', s)
    if novo != s:
        open(path, "w").write(novo)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        corrige(p)
