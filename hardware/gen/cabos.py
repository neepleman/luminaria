"""Desenha o diagrama do cabeamento base -> IHM -> fitas (hardware/cabos.svg).

Uso: python3 cabos.py   (sem dependências)
A tabela de vias abaixo é a mesma de hardware/CABOS.md: se mudar uma, mude a outra.
"""
import os

# (via, sinal, destino na base, destino em cima, cor do traço)
VIAS = [
    (1, "+3V3", "J9.1", "J1.1", "#b00000"),
    (2, "USB_DET", "J9.2", "J1.2", "#2a7a2a"),
    (3, "SOLAR_DET", "J9.3", "J1.3", "#2a7a2a"),
    (4, "VBAT_SENSE", "J9.4", "J1.4", "#2a7a2a"),
    (5, "PWM_Q", "J9.5", "J1.5", "#7a3fa0"),
    (6, "PWM_F", "J9.6", "J1.6", "#7a3fa0"),
    (7, "GND", "J9.7", "J1.7", "#000000"),
    (8, "GND", "J9.8", "J1.8", "#000000"),
    (9, "+12V", "J8.1", "PP A", "#e00000"),
    (10, "+12V", "J8.1", "PP A", "#e00000"),
    (11, "LED_F-", "J8.2", "PP A", "#0050d0"),
    (12, "LED_F-", "J8.2", "PP A", "#0050d0"),
    (13, "+12V", "J8.1", "PP B", "#e00000"),
    (14, "+12V", "J8.1", "PP B", "#e00000"),
    (15, "LED_Q-", "J8.3", "PP B", "#d06000"),
    (16, "LED_Q-", "J8.3", "PP B", "#d06000"),
]

W, H = 1480, 720
Y0, DY = 90, 28          # y da via 1 e espaçamento
XB = 250                 # borda direita da base
XM0, XM1 = 420, 760      # trecho com capa (manga)
XI = 820                 # borne J1 da IHM
XE = 960                 # emendas
XF = 1300                # fita


def y(v):
    return Y0 + (v - 1) * DY + (12 if v > 8 else 0)


s = []
a = s.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
  'font-family="DejaVu Sans, Arial, sans-serif" font-size="14">')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a('<text x="20" y="34" font-size="22" font-weight="bold">Cabeamento: base → IHM → fitas (manga 16×20 AWG + 2× PP 2×0,5 mm²)</text>')

# Base
a(f'<rect x="20" y="60" width="{XB-20}" height="{y(16)+40}" fill="none" stroke="#000" stroke-width="2"/>')
a(f'<text x="35" y="{y(16)+65}" font-weight="bold">BASE (no chão)</text>')
a(f'<text x="35" y="{y(16)+83}" font-size="12">step-down 3,3 V e XL4016 12 V</text>')
# J9
a(f'<rect x="{XB-70}" y="{y(1)-14}" width="70" height="{y(8)-y(1)+28}" fill="#eee" stroke="#000"/>')
a(f'<text x="{XB-120}" y="{y(1)+4}" font-weight="bold">J9</text>')
for v in range(1, 9):
    a(f'<text x="{XB-64}" y="{y(v)+5}" font-size="12">{v}</text>')
# J8
j8 = {1: y(10) + 4, 2: (y(11) + y(12)) / 2 + 30, 3: (y(15) + y(16)) / 2}
a(f'<rect x="{XB-70}" y="{j8[1]-18}" width="70" height="{j8[3]-j8[1]+36}" fill="#eee" stroke="#000"/>')
a(f'<text x="{XB-130}" y="{j8[1]+4}" font-weight="bold">J8</text>')
for p, txt in ((1, "1 +12V"), (2, "2 F−"), (3, "3 Q−")):
    a(f'<text x="{XB-64}" y="{j8[p]+5}" font-size="12">{txt}</text>')

# Rabicho e ponteiras no lado da base
a(f'<text x="{XB+8}" y="{y(9)-12}" font-size="11">rabicho 1,5 mm²</text>')
a(f'<text x="{XB+8}" y="{y(16)+50}" font-size="12">ponteiras 1,0 mm² (2 vias) em J8.2 e J8.3</text>')
for v, sig, b, t, c in VIAS:
    yy = y(v)
    if v <= 8:
        a(f'<line x1="{XB}" y1="{yy}" x2="{XI}" y2="{yy}" stroke="{c}" stroke-width="2.5"/>')
    else:
        p = int(b[-1])
        xj = XB + 40
        a(f'<line x1="{XB}" y1="{j8[p]}" x2="{xj}" y2="{j8[p]}" stroke="{c}" stroke-width="{6 if p == 1 else 4}"/>')
        a(f'<line x1="{xj}" y1="{j8[p]}" x2="{XB+130}" y2="{yy}" stroke="{c}" stroke-width="2.5"/>')
        a(f'<circle cx="{xj}" cy="{j8[p]}" r="4" fill="{c}"/>')
        a(f'<line x1="{XB+130}" y1="{yy}" x2="{XE}" y2="{yy}" stroke="{c}" stroke-width="2.5"/>')

# Capa do manga
a(f'<rect x="{XM0}" y="{y(1)-16}" width="{XM1-XM0}" height="{y(16)-y(1)+32}" rx="16" '
  'fill="#888" fill-opacity="0.18" stroke="#555" stroke-width="2" stroke-dasharray="8 4"/>')
a(f'<text x="{XM0+10}" y="{y(1)-24}" font-weight="bold">manga 16 × 20 AWG, Ø 10 mm, dentro do tripé</text>')
for v, sig, b, t, c in VIAS:
    a(f'<rect x="{XM0+30}" y="{y(v)-9}" width="135" height="18" fill="#fff" stroke="{c}"/>')
    a(f'<text x="{XM0+36}" y="{y(v)+5}" font-size="12">via {v:2d}  {sig}</text>')
    a(f'<rect x="{XM0+180}" y="{y(v)-9}" width="120" height="18" fill="#fff" stroke="#999"/>')
    a(f'<text x="{XM0+186}" y="{y(v)+5}" font-size="11" fill="#666">cor: ________</text>')

# IHM
a(f'<rect x="{XI}" y="{y(1)-14}" width="70" height="{y(8)-y(1)+28}" fill="#eee" stroke="#000"/>')
for v in range(1, 9):
    a(f'<text x="{XI+8}" y="{y(v)+5}" font-size="12">{v}</text>')
a(f'<text x="{XI+80}" y="{y(1)+5}" font-weight="bold">J1</text>')
a(f'<rect x="{XI-10}" y="60" width="{XE+70-XI}" height="{y(8)-30}" fill="none" stroke="#000" stroke-width="2"/>')
a(f'<rect x="{XE-20}" y="{y(9)-50}" width="{XF-XE+5}" height="{y(16)-y(9)+70}" fill="none" stroke="#000" stroke-dasharray="4 4"/>')
a(f'<text x="{XE-12}" y="{y(16)+36}" font-size="12">na altura da IHM: a capa do manga termina aqui</text>')
a(f'<text x="{XI+90}" y="{y(3)}" font-weight="bold">IHM</text>')
a(f'<text x="{XI+90}" y="{y(3)+18}" font-size="12">(altura do</text>')
a(f'<text x="{XI+90}" y="{y(3)+34}" font-size="12">operador)</text>')

# Emendas: 2 vias + 1 condutor do PP
pp = {"A": (y(10) + 6, y(12) - 6), "B": (y(14) + 6, y(16) - 6)}
emendas = [((9, 10), "A", 0, "#e00000"), ((11, 12), "A", 1, "#0050d0"),
           ((13, 14), "B", 0, "#e00000"), ((15, 16), "B", 1, "#d06000")]
for (v1, v2), cabo, k, c in emendas:
    ym = (y(v1) + y(v2)) / 2
    yp = pp[cabo][k]
    for v in (v1, v2):
        a(f'<line x1="{XE}" y1="{y(v)}" x2="{XE+25}" y2="{ym}" stroke="{c}" stroke-width="2.5"/>')
    a(f'<rect x="{XE+22}" y="{ym-8}" width="34" height="16" rx="4" fill="#fff" stroke="#000" stroke-width="1.5"/>')
    a(f'<line x1="{XE+56}" y1="{ym}" x2="{XE+90}" y2="{yp}" stroke="{c}" stroke-width="4"/>')
    a(f'<line x1="{XE+90}" y1="{yp}" x2="{XF}" y2="{yp}" stroke="{c}" stroke-width="4"/>')
a(f'<text x="{XE+75}" y="{y(9)-32}" font-size="12">emendas soldadas + termorretrátil</text>')
a(f'<text x="{XE+75}" y="{y(9)-17}" font-size="12">(escalonadas, 2 vias → 1 condutor)</text>')
for cabo, nome in (("A", "PP A 2×0,5 mm² · FRIO"), ("B", "PP B 2×0,5 mm² · QUENTE")):
    y1, y2 = pp[cabo]
    a(f'<rect x="{XE+110}" y="{y1-12}" width="150" height="{y2-y1+24}" rx="10" '
      'fill="#000" fill-opacity="0.08" stroke="#000" stroke-width="1.5"/>')
    a(f'<text x="{XE+112}" y="{y1-18}" font-size="12" font-weight="bold">{nome}</text>')

# Fita
yt, yb = pp["A"][0] - 30, pp["B"][1] + 30
a(f'<rect x="{XF}" y="{yt}" width="130" height="{yb-yt}" fill="#fff6d0" stroke="#000" stroke-width="2"/>')
a(f'<text x="{XF+8}" y="{yt-10}" font-weight="bold">FITA CCT (topo)</text>')
yv = (pp["A"][0] + pp["B"][0]) / 2
for (yy, txt) in ((pp["A"][0], "V+ (12 V)"), (pp["A"][1], "C / CW (frio)"),
                  (pp["B"][0], "V+ (12 V)"), (pp["B"][1], "W / WW (quente)")):
    a(f'<circle cx="{XF}" cy="{yy}" r="5" fill="#000"/>')
    a(f'<text x="{XF+10}" y="{yy+5}" font-size="12">{txt}</text>')
a(f'<text x="{XF+10}" y="{yb+18}" font-size="11">os dois V+ no mesmo pad</text>')

# Legenda
ly = H - 50
leg = [("#e00000", "+12V (4 vias)"), ("#0050d0", "LED_F− frio (2 vias)"), ("#d06000", "LED_Q− quente (2 vias)"),
       ("#b00000", "+3V3"), ("#000000", "GND"), ("#2a7a2a", "medidas (analógicas)"), ("#7a3fa0", "PWM")]
x = 20
for c, t in leg:
    a(f'<line x1="{x}" y1="{ly}" x2="{x+30}" y2="{ly}" stroke="{c}" stroke-width="4"/>')
    a(f'<text x="{x+36}" y="{ly+5}" font-size="13">{t}</text>')
    x += 50 + 8 * len(t)
a(f'<text x="20" y="{ly+32}" font-size="13">Nunca ligue LED_F−/LED_Q− ao GND (vias 7 e 8) nem leve +12 V para a IHM: '
  'cada PP leva a ida (+12 V) e a volta do seu canal juntas.</text>')
a('</svg>')

saida = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cabos.svg")
with open(saida, "w") as f:
    f.write("\n".join(s))
print("ok", os.path.normpath(saida))
