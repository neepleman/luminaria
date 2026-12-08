"""Gera o guia de montagem por etapas (<placa>/<placa>-guia-de-montagem.html).

Cada etapa tem um desenho da placa, vista de cima, em preto e branco:
- componentes da etapa em preto, com referencia e valor;
- componentes das outras etapas em cinza claro;
- jumpers (fios por cima) em vermelho.
Depois vem a lista de pecas e o teste a fazer antes de seguir.

Roda com o Python do KiCad (pcbnew). O PDF sai de imprime_pdf.js.
Uso: python guia_montagem.py [base|ihm]
"""
import html
import os
import re
import subprocess
import sys
import tempfile

import pcbnew

from design import BOARDS

AQUI = os.path.dirname(os.path.abspath(__file__))
HW = os.path.join(AQUI, "..")

# Cores no SVG exportado pelo KiCad (tema padrao) -> cores do guia
COR_SILK, COR_FAB, COR_CU, COR_BORDA, COR_JUMPER = "#F2EDA1", "#AFAFAF", "#C83434", "#D0D2CD", "#5994DC"

J9 = "J9 (cabo): 1 = +3V3, 2 = USB_DET, 3 = SOLAR_DET, 4 = VBAT_SENSE, 5 = PWM_Q, 6 = PWM_F, 7 e 8 = GND"

ETAPAS = {
    "base": [
        ("Jumpers", "W*", [
            "Faça cada jumper com fio rígido de cobre de 0,8 mm (AWG 20), rente à placa, do lado dos componentes.",
            "Multímetro em continuidade: o GND tem que apitar entre J1 (pino 2), J4 (pino 2), J5 (pino 1), J9 (pinos 7 e 8) e o pino da direita (fonte) dos IRF3205 Q3 e Q6.",
            "Sem continuidade entre GND e: J1 pino 1, J3, J4 pino 1, J5 pino 2, J6 pinos 3 e 4. Se apitar, há cobre mal isolado.",
        ]),
        ("Entrada da bateria", "J1 F1 J3", [
            "Use fonte de bancada de 12 a 16 V com limite de corrente em 100 mA no lugar da bateria (ou a bateria, com o fusível).",
            "Sem fusível: 0 V entre o pino de baixo do F1 e o GND. Com fusível: tensão da fonte.",
            "Chave em J3 ligada: tensão da fonte em J4 pino 1 (VBAT_SW). Desligada: 0 V.",
            "Consumo praticamente zero (nada mais está ligado).",
        ]),
        ("12 V das fitas", "J4 J5 C1 J8", [
            "Regule o XL4016 em 12,0 V FORA da placa, sem carga, antes de ligar nos bornes J4 (entrada) e J5 (saída).",
            "J5: pino 1 (quadrado) = GND, pino 2 = +12 V. C1: o lado + vai no furo quadrado.",
            "Medir +12 V entre J8 pino 1 e GND.",
            "AINDA NÃO ligue a fita em J8: os gates dos IRF3205 estão soltos até a etapa 5 e o MOSFET pode conduzir pela metade e esquentar.",
        ]),
        ("3,3 V da IHM", "J6 J9", [
            "Regule o step-down de 3,3 V em 3,30 V FORA da placa, antes de ligar em J6.",
            "J6: 1 e 2 = GND, 3 = +3V3 (saída), 4 = VBAT_SW (entrada).",
            "Medir 3,30 V entre J9 pino 1 e J9 pino 7.",
            J9,
        ]),
        ("Canal QUENTE", "R1 R2 R3 R4 R5 R6", [
            "Agora pode ligar a fita em J8: 1 = +12 V, 2 = negativo da fita fria, 3 = negativo da fita quente.",
            "J9 pino 5 (PWM_Q) solto: fita quente apagada e 0 V no gate do Q3 (pino da esquerda).",
            "Ligue um fio de J9 pino 1 (+3V3) a J9 pino 5: fita quente acesa no máximo e 11 a 12 V no gate do Q3.",
            "Deixe aceso 1 minuto: o Q3 deve ficar frio ou morno. Se esquentar, desligue e confira R5/R6 e o BC557 (Q2).",
        ]),
        ("Canal FRIO", "R7 R8 R9 R10 R11 R12", [
            "Mesmo teste do canal quente, com J9 pino 6 (PWM_F): a fita fria acende e o gate do Q6 vai a 11 a 12 V.",
            "Com os dois pinos (5 e 6) ligados ao +3V3, as duas fitas acesas juntas.",
        ]),
        ("Leitura da bateria", "R13 R14 C2", [
            "Medir J9 pino 4: tensão da bateria dividida por 7,67 (16,0 V -> 2,09 V). O multímetro pode ler 1 a 2% abaixo.",
            "Chave desligada: 0 V no pino 4 (o divisor não drena a bateria).",
        ]),
        ("Carregadores", "D2 D3 J10 J11 R15 R16 R17 R18 C3 C4", [
            "D2 e D3 (SR560): a faixa do diodo (catodo, K) vai do lado marcado K na placa.",
            "Regule cada XL4005 em 16,8 V e 2 a 3 A FORA da placa, antes de ligar em J10 (solar) e J11 (USB-C).",
            "Carregador solar ligado: J9 pino 3 = 1,5 V aprox. Desligado: 0 V. O mesmo para o USB no pino 2.",
            "Com o carregador desligado e a bateria ligada, 0 V nos bornes J10/J11 (o diodo bloqueia a volta).",
        ]),
    ],
    "ihm": [
        ("Jumpers", "W*", [
            "Faça cada jumper com fio rígido de 0,8 mm (AWG 20), rente à placa.",
            "Continuidade do GND entre J1 (pinos 7 e 8), pinos 14, 20 e 26 da barra do DevKit e o pino 1 dos J4 e J5.",
            "Sem continuidade entre +3V3 (J1 pino 1) e GND.",
        ]),
        ("Alimentação e barras do DevKit", "J1 C1 C2 U1", [
            "Solde só as barras fêmea do U1, SEM o DevKit encaixado.",
            "Ligue o cabo da base (base já testada): 3,3 V entre o pino 1 da barra (quadrado) e o pino 14.",
            "C1: o lado + vai no furo quadrado.",
        ]),
        ("ESP32", "", [
            "Encaixe o DevKit com a antena para o lado marcado ANTENA. Chave geral DESLIGADA.",
            "Pelo USB, grave um teste simples (piscar o LED do DevKit e escrever na serial).",
            "Tire o USB, ligue a chave geral: o teste roda alimentado pela base.",
        ]),
        ("Entradas analógicas e LDR", "R1 R2 R3 C3 R4 C4 J8", [
            "Pela serial, leia GPIO34 (bateria), 36 (USB), 39 (solar) e 35 (LDR).",
            "Bateria: leitura x 7,67 = tensão da bateria. LDR: mais luz = valor maior.",
        ]),
        ("Display", "J2", [
            "Display IPS 240x240 ST7789: SCK = GPIO23, MOSI = GPIO22, RES = GPIO21, DC = GPIO19, BLK = GPIO18, SPI modo 3.",
            "Teste com uma tela colorida e o backlight por PWM.",
        ]),
        ("Controles", "J3 J4 J5 SW1", [
            "Encoder KY-040: CLK = GPIO25, DT = GPIO26, SW = GPIO27. Touch +: GPIO17, touch -: GPIO16. Botão MAX: GPIO13.",
            "Teste cada um pela serial.",
        ]),
        ("Buzzer", "R5 R6 Q1 D1 BZ1", [
            "BZ1: o lado + vai no furo marcado +. D1: a faixa (catodo, K) do lado marcado K.",
            "ledcWriteTone no GPIO4: o buzzer toca. No boot ele fica em silêncio (R6).",
        ]),
    ],
}


def partes(lista):
    if lista == "W*":
        return set()
    return set(lista.split())


def desenho(nome, destaque, jumpers_destaque):
    """SVG da placa com os componentes de 'destaque' em preto e o resto em cinza."""
    pcb = os.path.join(HW, nome, nome + ".kicad_pcb")
    b = pcbnew.LoadBoard(pcb)
    vals = {c["ref"]: c["val"] for c in next(d for d in BOARDS if d["name"] == nome)["comps"]}
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        if ref in destaque:
            r = fp.Reference()
            r.SetText(f"{ref} {vals.get(ref, '')}" if ref.startswith(("R", "C", "D", "Q", "F")) else ref)
            r.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.2), pcbnew.FromMM(1.2)))
            r.SetTextThickness(pcbnew.FromMM(0.25))
            for it in fp.GraphicalItems():
                if it.GetLayer() == pcbnew.F_SilkS and hasattr(it, "SetWidth"):
                    it.SetWidth(pcbnew.FromMM(0.3))
        else:
            fp.Reference().SetLayer(pcbnew.F_Fab)
            for it in fp.GraphicalItems():
                if it.GetLayer() == pcbnew.F_SilkS:
                    it.SetLayer(pcbnew.F_Fab)
        fp.Value().SetVisible(False)
    # jumpers: o fio (F.Cu) vira linha no Cmts.User, para ter cor propria
    for t in list(b.GetTracks()):
        if t.Type() == pcbnew.PCB_TRACE_T and t.GetLayer() == pcbnew.F_Cu:
            s = pcbnew.PCB_SHAPE(b)
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(t.GetStart())
            s.SetEnd(t.GetEnd())
            s.SetWidth(pcbnew.FromMM(0.9 if jumpers_destaque else 0.5))
            s.SetLayer(pcbnew.Cmts_User)
            b.Add(s)
            b.Remove(t)
    for d in b.GetDrawings():
        if isinstance(d, pcbnew.PCB_TEXT) and re.fullmatch(r"W\d+", d.GetText()):
            d.SetLayer(pcbnew.F_SilkS if jumpers_destaque else pcbnew.F_Fab)
            if jumpers_destaque:
                d.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.2), pcbnew.FromMM(1.2)))
                d.SetTextThickness(pcbnew.FromMM(0.25))
    tmp = tempfile.mkdtemp()
    p = os.path.join(tmp, "g.kicad_pcb")
    pcbnew.SaveBoard(p, b)
    svg = os.path.join(tmp, "g.svg")
    subprocess.run(["kicad-cli", "pcb", "export", "svg", "--layers", "F.Fab,F.Cu,Cmts.User,F.SilkS,Edge.Cuts",
                    "--exclude-drawing-sheet", "--page-size-mode", "2", "-o", svg, p],
                   check=True, capture_output=True)
    s = open(svg).read()
    s = s[s.index("<svg"):]
    s = (s.replace(COR_SILK, "#000000").replace(COR_FAB, "#C4C4C4").replace(COR_CU, "#9A9A9A")
          .replace(COR_BORDA, "#000000").replace(COR_JUMPER, "#D00000" if jumpers_destaque else "#E08080")
          .replace("#ECECEC", "#FFFFFF"))
    s = re.sub(r'width="[\d.]+mm" height="[\d.]+mm"', 'width="100%" height="100%"', s, count=1)
    return s


CSS = """
@page { size: A4 landscape; margin: 10mm; }
body { font-family: sans-serif; color: #000; margin: 0; }
.pag { page-break-after: always; display: grid; grid-template-columns: 66% 32%; gap: 4mm; height: 188mm; }
.pag > div { min-width: 0; overflow-wrap: break-word; }
ol { padding-left: 5mm; }
.pag:last-child { page-break-after: auto; }
.des { border: 1px solid #999; padding: 3mm; display: flex; align-items: center; justify-content: center; }
.des svg { max-height: 175mm; }
h1 { font-size: 16pt; margin: 0 0 2mm; } h2 { font-size: 12pt; margin: 3mm 0 1mm; }
table { border-collapse: collapse; font-size: 10pt; } td, th { border: 1px solid #999; padding: 1mm 2mm; text-align: left; }
li { font-size: 10pt; margin-bottom: 1.5mm; }
.leg { font-size: 9pt; color: #333; }
"""


def guia(nome):
    d = next(x for x in BOARDS if x["name"] == nome)
    vals = {c["ref"]: c["val"] for c in d["comps"]}
    paginas = []
    for i, (titulo, lista, testes) in enumerate(ETAPAS[nome], 1):
        dest = partes(lista)
        svg = desenho(nome, dest, lista == "W*")
        if lista == "W*":
            tab = "<p>Fios por cima da placa, em vermelho no desenho (W1, W2...).</p>"
        elif dest:
            linhas = "".join(f"<tr><td><b>{r}</b></td><td>{html.escape(vals[r])}</td></tr>"
                             for r in sorted(dest, key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r)))))
            tab = f"<table><tr><th>Ref.</th><th>Valor / função</th></tr>{linhas}</table>"
        else:
            tab = ""
        itens = "".join(f"<li>{html.escape(t)}</li>" for t in testes)
        paginas.append(f"""<div class="pag"><div class="des">{svg}</div><div>
<h1>{d['name'].upper()} - etapa {i}: {html.escape(titulo)}</h1>
<p class="leg">Vista de cima. Preto = soldar agora; cinza = outras etapas; vermelho = jumpers.
Furo quadrado = pino 1.</p>
<h2>Peças</h2>{tab}<h2>Teste antes de seguir</h2><ol>{itens}</ol></div></div>""")
    out = os.path.join(HW, nome, nome + "-guia-de-montagem.html")
    with open(out, "w") as f:
        f.write(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>"
                + "".join(paginas) + "</body></html>")
    return out


if __name__ == "__main__":
    for n in sys.argv[1:] or ["base", "ihm"]:
        print(guia(n))
