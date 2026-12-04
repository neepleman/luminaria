"""Descricao das duas placas da Luminaria (fonte unica das conexoes).

Cada componente: ref, lib_id, valor, footprint, posicao no esquematico (mm),
rotacao e o mapa {numero_do_pino: rede}. Rede None = pino sem conexao.

Este arquivo alimenta o gerador do esquematico (gen_sch.py) e, depois,
o gerador do PCB, para que os dois nunca fiquem diferentes.
"""

FP_R = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"
FP_C = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
FP_CP8 = "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"
FP_CP10 = "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm"
FP_TO92 = "Package_TO_SOT_THT:TO-92_Inline_Wide"
FP_TO220 = "Package_TO_SOT_THT:TO-220-3_Vertical"
FP_D = "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal"
FP_SW = "Button_Switch_THT:SW_PUSH_6mm"


def FP_BORNE(n):
    return f"TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-{n}-5.08_1x0{n}_P5.08mm_Horizontal"


def FP_SOQUETE(n):
    return f"Connector_PinSocket_2.54mm:PinSocket_1x{n:02d}_P2.54mm_Vertical"


def FP_BARRA(n):
    return f"Connector_PinHeader_2.54mm:PinHeader_1x{n:02d}_P2.54mm_Vertical"


def C(ref, lib, val, fp, x, y, pins, rot=0, desc=""):
    return dict(ref=ref, lib=lib, val=val, fp=fp, x=x, y=y, rot=rot, pins=pins, desc=desc)


# Redes que viram simbolo de alimentacao no esquematico
POWER_NETS = {"GND", "+5V", "+12V", "+3V3"}

# Pinagem do cabo entre a base e a IHM (igual nas duas placas)
CABO = {
    "1": "+5V",
    "2": "GND",
    "3": "PWM_Q",
    "4": "PWM_F",
    "5": "VBAT_SENSE",
    "6": "AUX1",
    "7": "AUX2",
    "8": "GND",
}


# ---------------------------------------------------------------- BASE --
def canal(sufixo, x0, y0, n0, q0, desc):
    """Driver nao inversor NPN + PNP + MOSFET canal N (um canal de cor)."""
    s = sufixo
    r = lambda i: f"R{n0 + i}"
    q = lambda i: f"Q{q0 + i}"
    pwm, b1, c1, b2, c2, g, led = (f"PWM_{s}", f"Q_B1_{s}", f"Q_C1_{s}", f"Q_B2_{s}",
                                   f"Q_C2_{s}", f"GATE_{s}", f"LED_{s}-")
    return [
        C(r(0), "Device:R", "1k", FP_R, x0, y0, {"1": pwm, "2": b1}, desc=desc),
        C(r(1), "Device:R", "10k", FP_R, x0 + 12.7, y0, {"1": b1, "2": "GND"}),
        C(q(0), "Device:Q_NPN_CBE", "BC547", FP_TO92, x0 + 27.94, y0, {"1": c1, "2": b1, "3": "GND"}),
        C(r(2), "Device:R", "2k2", FP_R, x0 + 43.18, y0, {"1": c1, "2": b2}),
        C(r(3), "Device:R", "10k", FP_R, x0 + 55.88, y0, {"1": "+12V", "2": b2}),
        C(q(1), "Device:Q_PNP_CBE", "BC557", FP_TO92, x0 + 71.12, y0, {"1": c2, "2": b2, "3": "+12V"}),
        C(r(4), "Device:R", "100", FP_R, x0 + 86.36, y0, {"1": c2, "2": g}),
        C(r(5), "Device:R", "1k", FP_R, x0 + 99.06, y0, {"1": g, "2": "GND"}),
        C(q(2), "Device:Q_NMOS_GDS", "IRFZ44N", FP_TO220, x0 + 114.3, y0, {"1": g, "2": led, "3": "GND"}),
    ]


BASE = dict(
    name="base",
    title="Luminaria - Placa da BASE (potencia)",
    comps=(
        canal("Q", 30.48, 81.28, 1, 1, "Canal QUENTE")
        + canal("F", 30.48, 132.08, 7, 4, "Canal FRIO")
        + [
            # Entradas e saidas
            C("J1", "Connector:Screw_Terminal_01x02", "BATERIA", FP_BORNE(2), 228.6, 76.2,
              {"1": "VBAT", "2": "GND"}),
            C("J2", "Connector:Screw_Terminal_01x02", "12V_XL4016", FP_BORNE(2), 228.6, 99.06,
              {"1": "+12V", "2": "GND"}),
            C("J3", "Connector:Screw_Terminal_01x03", "FITA_CCT", FP_BORNE(3), 228.6, 124.46,
              {"1": "+12V", "2": "LED_Q-", "3": "LED_F-"}),
            C("J4", "Connector:Screw_Terminal_01x08", "CABO_IHM", FP_BORNE(8), 292.1, 91.44,
              dict(CABO)),
            C("J5", "Connector_Generic:Conn_01x04", "AUX_BASE", FP_BARRA(4), 292.1, 132.08,
              {"1": "+5V", "2": "AUX1", "3": "AUX2", "4": "GND"}),
            # 5 V para o ESP32
            C("U1", "Regulator_Linear:L7805", "L7805", FP_TO220, 60.96, 193.04,
              {"1": "+12V", "2": "GND", "3": "+5V"}),
            C("C1", "Device:C", "330n", FP_C, 40.64, 195.58, {"1": "+12V", "2": "GND"}),
            C("C2", "Device:C", "100n", FP_C, 81.28, 195.58, {"1": "+5V", "2": "GND"}),
            C("C3", "Device:C_Polarized", "100u 16V", FP_CP8, 93.98, 195.58, {"1": "+5V", "2": "GND"}),
            C("C4", "Device:C_Polarized", "470u 25V", FP_CP10, 116.84, 195.58, {"1": "+12V", "2": "GND"}),
            # Divisor de tensao da bateria (16,8 V -> 2,19 V)
            C("R13", "Device:R", "100k", FP_R, 157.48, 195.58, {"1": "VBAT", "2": "VBAT_SENSE"}),
            C("R14", "Device:R", "15k", FP_R, 170.18, 195.58, {"1": "VBAT_SENSE", "2": "GND"}),
            C("C5", "Device:C", "100n", FP_C, 182.88, 195.58, {"1": "VBAT_SENSE", "2": "GND"}),
        ]
    ),
    flags=[("+12V", 228.6, 160.02), ("GND", 241.3, 160.02)],
    notes=[
        (25.4, 45.72, 2.5, "DRIVERS DOS LEDs - PWM 1 a 2 kHz"),
        (25.4, 50.8, 1.5, "Nao inversor: ESP32 travado, em boot ou cabo solto = LED APAGADO"),
        (25.4, 55.88, 1.5, "PWM -> R1 -> BC547 -> BC557 -> gate 0/12 V -> IRFZ44N no lado do GND da fita"),
        (25.4, 66.04, 2, "Canal QUENTE"),
        (25.4, 116.84, 2, "Canal FRIO"),
        (25.4, 170.18, 2.5, "ALIMENTACAO DO ESP32"),
        (25.4, 175.26, 1.5, "U1 aceita substituto chaveado pino a pino (ex.: R-78E5.0)"),
        (147.32, 170.18, 2.5, "LEITURA DA BATERIA"),
        (147.32, 175.26, 1.5, "VBAT max 16,8 V -> VBAT_SENSE 2,19 V (ADC1)"),
        (215.9, 45.72, 2.5, "CONECTORES"),
        (215.9, 50.8, 1.5, "J1: bateria apos fusivel e chave geral"),
        (215.9, 55.88, 1.5, "J2: saida do XL4016 ajustada em 12,0 V"),
        (271.78, 149.86, 1.5, "J4 -> cabo para a IHM (mesma pinagem nas duas placas)"),
    ],
)


# ----------------------------------------------------------------- IHM --
ESP = {
    # Lado esquerdo (J2 do DevKitC, pinos 1-19, antena para cima)
    "1": "+3V3", "2": None, "3": "AUX1_ADC", "4": "AUX2_ADC", "5": "LDR_AO",
    "6": "VBAT_ADC", "7": "ENC_A", "8": "ENC_B", "9": "PWM_Q", "10": "PWM_F",
    "11": "ENC_SW", "12": None, "13": None, "14": "GND", "15": None,
    "16": None, "17": None, "18": None, "19": "5V_ESP",
    # Lado direito (J3 do DevKitC, pinos 20-38)
    "20": "GND", "21": "IO23", "22": "I2C_SCL", "23": None, "24": None,
    "25": "I2C_SDA", "26": "GND", "27": "IO19", "28": "BTN_MAX", "29": None,
    "30": "TOUCH_DOWN", "31": "TOUCH_UP", "32": None, "33": None, "34": None,
    "35": None, "36": None, "37": None, "38": None,
}

IHM = dict(
    name="ihm",
    title="Luminaria - Placa da IHM (ESP32 e controles)",
    comps=[
        C("U1", "luminaria:ESP32_DevKitC_38", "ESP32-DevKitC-38 (WROOM-32, CP2102)",
          "luminaria:ESP32_DevKitC_38_P25.4mm", 127.0, 116.84, ESP),
        C("J1", "Connector:Screw_Terminal_01x08", "CABO_BASE", FP_BORNE(8), 50.8, 101.6, dict(CABO)),
        C("D1", "Device:D_Schottky", "1N5819", FP_D, 50.8, 170.18, {"1": "5V_ESP", "2": "+5V"}),
        C("C1", "Device:C_Polarized", "100u 10V", FP_CP8, 71.12, 172.72, {"1": "5V_ESP", "2": "GND"}),
        C("C2", "Device:C", "100n", FP_C, 83.82, 172.72, {"1": "+3V3", "2": "GND"}),
        # Entradas analogicas vindas do cabo (resistor serie + filtro)
        C("R1", "Device:R", "1k", FP_R, 30.48, 223.52, {"1": "VBAT_SENSE", "2": "VBAT_ADC"}),
        C("C3", "Device:C", "100n", FP_C, 43.18, 223.52, {"1": "VBAT_ADC", "2": "GND"}),
        C("R2", "Device:R", "1k", FP_R, 58.42, 223.52, {"1": "AUX1", "2": "AUX1_ADC"}),
        C("R3", "Device:R", "1k", FP_R, 71.12, 223.52, {"1": "AUX2", "2": "AUX2_ADC"}),
        # Perifericos
        C("J2", "Connector_Generic:Conn_01x04", "OLED_0.96_I2C", FP_SOQUETE(4), 203.2, 66.04,
          {"1": "GND", "2": "+3V3", "3": "I2C_SCL", "4": "I2C_SDA"}),
        C("J3", "Connector_Generic:Conn_01x05", "KY-040", FP_BARRA(5), 203.2, 91.44,
          {"1": "ENC_A", "2": "ENC_B", "3": "ENC_SW", "4": "+3V3", "5": "GND"}),
        C("J4", "Connector_Generic:Conn_01x03", "TOUCH_MAIS", FP_BARRA(3), 203.2, 116.84,
          {"1": "GND", "2": "TOUCH_UP", "3": "+3V3"}),
        C("J5", "Connector_Generic:Conn_01x03", "TOUCH_MENOS", FP_BARRA(3), 203.2, 137.16,
          {"1": "GND", "2": "TOUCH_DOWN", "3": "+3V3"}),
        C("J6", "Connector_Generic:Conn_01x04", "MODULO_LDR", FP_BARRA(4), 203.2, 160.02,
          {"1": "+3V3", "2": "GND", "3": None, "4": "LDR_AO"}),
        C("C4", "Device:C", "100n", FP_C, 228.6, 165.1, {"1": "LDR_AO", "2": "GND"}),
        C("SW1", "Switch:SW_Push", "BTN_MAX (interno)", FP_SW, 254.0, 66.04, {"1": "BTN_MAX", "2": "GND"}),
        C("J7", "Connector_Generic:Conn_01x04", "EXPANSAO", FP_BARRA(4), 254.0, 96.52,
          {"1": "+3V3", "2": "IO19", "3": "IO23", "4": "GND"}),
    ],
    flags=[("+5V", 109.22, 170.18), ("GND", 121.92, 170.18), ("5V_ESP", 134.62, 170.18)],
    notes=[
        (25.4, 45.72, 2.5, "IHM - ESP32 DevKitC 38 pinos em barra femea"),
        (25.4, 53.34, 1.5, "MEDIR o espacamento entre fileiras do seu DevKit (footprint assume 25,4 mm)"),
        (25.4, 152.4, 2.5, "ALIMENTACAO"),
        (25.4, 157.48, 1.5, "D1 impede o USB do DevKit de alimentar o cabo de volta"),
        (25.4, 200.66, 2.5, "ENTRADAS ANALOGICAS DO CABO"),
        (25.4, 205.74, 1.5, "So ADC1 (GPIO34/35/36/39): funciona com WiFi ligado"),
        (190.5, 45.72, 2.5, "PERIFERICOS (todos em 3,3 V)"),
        (190.5, 50.8, 1.5, "CONFIRA a ordem dos pinos de cada modulo antes de soldar"),
        (190.5, 187.96, 1.5, "KY-040: CLK/DT ja tem pull-up no modulo; SW usa INPUT_PULLUP"),
        (190.5, 193.04, 1.5, "TTP223: saida ativa em nivel alto (padrao)"),
        (248.92, 111.76, 1.5, "J7: reserva p/ buzzer, NTC etc."),
    ],
)

BOARDS = [BASE, IHM]
