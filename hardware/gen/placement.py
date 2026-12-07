"""Posicao (x, y, rotacao) de cada componente nas placas, em mm, vista de cima.

Rotacao em graus anti-horario (padrao KiCad). Bornes: 0 = entrada do fio
para baixo, 180 = para cima, 90 = para a direita, 270 = para a esquerda.
"""


def canal(r0, q0, y0, x0=30.48):
    """Uma linha do driver: R(PWM) R(pull-down) BC547 R R BC557 R R MOSFET."""
    R = lambda i: f"R{r0 + i}"
    Q = lambda i: f"Q{q0 + i}"
    return {
        R(0): (x0, y0, 270), R(1): (x0 + 5.08, y0, 270),
        Q(0): (x0 + 10.16, y0 + 5.08, 0),
        R(2): (x0 + 20.32, y0, 270), R(3): (x0 + 25.4, y0, 270),
        Q(1): (x0 + 30.48, y0 + 5.08, 0),
        R(4): (x0 + 40.64, y0, 270), R(5): (x0 + 45.72, y0, 270),
        Q(2): (x0 + 50.8, y0 + 7.62, 0),
    }


BASE = {
    # linha de cima: bornes com entrada do fio para cima (pino 1 a direita).
    # O GND passa por cima dos pads (entre os pads e a borda).
    "J10": (10.16, 6.35, 180), "J11": (22.86, 6.35, 180), "J1": (35.56, 6.35, 180),
    "J3": (48.26, 6.35, 180), "J4": (60.96, 6.35, 180), "J6": (83.82, 6.35, 180),
    "F1": (35.56, 15.24, 270),
    "D2": (10.16, 37.74, 90), "D3": (22.86, 37.74, 90),
    # deteccao de carregador
    "R17": (5.08, 13.97, 270), "R15": (16.51, 13.97, 270),
    "R18": (5.08, 43.18, 270), "C4": (10.16, 45.72, 270),
    "R16": (15.24, 43.18, 270), "C3": (20.32, 45.72, 270),
    # divisor da bateria
    "R13": (27.94, 43.18, 270), "R14": (33.02, 43.18, 270), "C2": (38.1, 45.72, 270),
    # saidas: fita e 12 V na borda direita, cabo embaixo
    "J8": (110.49, 40.64, 90), "J5": (110.49, 55.88, 90), "C1": (93.98, 57.15, 0),
    "J9": (7.62, 66.04, 0),
}
BASE.update(canal(1, 1, 17.78, 45.72))   # canal QUENTE em cima
BASE.update(canal(7, 4, 38.1, 45.72))    # canal FRIO embaixo

IHM = {
    # ESP32: pino 1 (3V3) em (30, 18). Fileira esquerda x=30, direita x=55,4.
    "U1": (30.0, 18.0, 0),
    # cabo da base a esquerda, na mesma ordem dos pinos do DevKit
    "J1": (6.35, 16.0, 270),
    "R2": (13.97, 21.08, 0), "R3": (13.97, 26.16, 0), "R1": (13.97, 31.24, 0),
    "SW1": (10.16, 60.96, 0),
    # desacoplamento no topo, entre o 3V3 (que contorna o DevKit por cima) e o GND_D
    "C1": (64.46, 5.08, 180), "C2": (66.04, 12.7, 180),
    # sob o DevKit (componentes baixos), GND_D vindo do pino 26
    "C3": (35.56, 24.13, 0), "R4": (34.29, 30.48, 0), "C4": (39.37, 36.83, 0),
    # embaixo: encoder e LDR
    "J3": (43.18, 72.39, 270), "J8": (50.8, 72.39, 270),
    # direita: display, touch e buzzer
    "J2": (66.04, 18.0, 0),
    "J4": (64.77, 45.94, 180), "J5": (76.2, 50.8, 180),
    "R5": (60.96, 55.88, 0), "R6": (60.96, 60.96, 0), "Q1": (76.2, 62.23, 0),
    "BZ1": (68.58, 72.39, 0), "D1": (68.58, 81.28, 0),
}

PLACEMENT = {"base": BASE, "ihm": IHM}
