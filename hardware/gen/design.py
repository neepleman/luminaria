"""Descricao das duas placas da Luminaria (fonte unica das conexoes).

Cada componente: ref, lib_id, valor, footprint, posicao no esquematico (mm),
rotacao e o mapa {numero_do_pino: rede}. Rede None = pino sem conexao.

Este arquivo alimenta o gerador do esquematico (gen_sch.py) e o gerador
do PCB, para que os dois nunca fiquem diferentes.

Rev 2 (07/12/2026):
- MOSFET IRF3205 (canal N comum, gate acionada a 12 V pelo BC557)
- ESP32 alimentado direto em 3,3 V por step-down a partir da bateria (sem 7805)
- Fusivel na entrada da bateria, chave geral e deteccao de USB-C/solar
- Divisor da bateria de alta impedancia depois da chave geral
- Display IPS 240x240 ST7789 (SPI), LDR direto (sem modulo), buzzer
"""

FP_R = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"
FP_C = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
FP_CP8 = "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"
FP_CP10 = "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm"
FP_TO92 = "Package_TO_SOT_THT:TO-92_Inline_Wide"
FP_TO220 = "Package_TO_SOT_THT:TO-220-3_Vertical"
FP_D = "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal"
FP_SW = "Button_Switch_THT:SW_PUSH_6mm"
FP_FUSE = "Fuse:Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open"
FP_D_POT = "Diode_THT:D_DO-201AD_P15.24mm_Horizontal"
FP_BUZZER = "Buzzer_Beeper:Buzzer_12x9.5RM7.6"


def FP_BORNE(n):
    return f"TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-{n}-5.08_1x{n:02d}_P5.08mm_Horizontal"


def FP_BARRA(n):
    return f"Connector_PinHeader_2.54mm:PinHeader_1x{n:02d}_P2.54mm_Vertical"


def C(ref, lib, val, fp, x, y, pins, rot=0):
    return dict(ref=ref, lib=lib, val=val, fp=fp, x=x, y=y, rot=rot, pins=pins)


def R(ref, val, x, y, a, b):
    return C(ref, "Device:R", val, FP_R, x, y, {"1": a, "2": b})


def CAP(ref, val, x, y, a, b="GND"):
    return C(ref, "Device:C", val, FP_C, x, y, {"1": a, "2": b})


def BORNE(ref, val, x, y, *nets):
    n = len(nets)
    return C(ref, f"Connector:Screw_Terminal_01x{n:02d}", val, FP_BORNE(n), x, y,
             {str(i + 1): net for i, net in enumerate(nets)})


def BARRA(ref, val, x, y, *nets):
    n = len(nets)
    return C(ref, f"Connector_Generic:Conn_01x{n:02d}", val, FP_BARRA(n), x, y,
             {str(i + 1): net for i, net in enumerate(nets)})


# Redes que viram simbolo de alimentacao no esquematico
POWER_NETS = {"GND", "+12V", "+3V3"}

# Pinagem do cabo entre a base e a IHM (igual nas duas placas)
CABO = ("+3V3", "USB_DET", "SOLAR_DET", "VBAT_SENSE", "PWM_Q", "PWM_F", "GND", "GND")


# ---------------------------------------------------------------- BASE --
def canal(s, x0, y0, n0, q0):
    """Driver nao inversor NPN + PNP + MOSFET canal N (um canal de cor)."""
    r = lambda i: f"R{n0 + i}"
    q = lambda i: f"Q{q0 + i}"
    pwm, b1, c1, b2, c2, g, led = (f"PWM_{s}", f"Q_B1_{s}", f"Q_C1_{s}", f"Q_B2_{s}",
                                   f"Q_C2_{s}", f"GATE_{s}", f"LED_{s}-")
    return [
        R(r(0), "1k", x0, y0, pwm, b1),
        R(r(1), "10k", x0 + 12.7, y0, b1, "GND"),
        C(q(0), "Device:Q_NPN_CBE", "BC547", FP_TO92, x0 + 27.94, y0, {"1": c1, "2": b1, "3": "GND"}),
        R(r(2), "2k2", x0 + 43.18, y0, c1, b2),
        R(r(3), "10k", x0 + 55.88, y0, "+12V", b2),
        C(q(1), "Device:Q_PNP_CBE", "BC557", FP_TO92, x0 + 71.12, y0, {"1": c2, "2": b2, "3": "+12V"}),
        R(r(4), "100", x0 + 86.36, y0, c2, g),
        R(r(5), "1k", x0 + 99.06, y0, g, "GND"),
        C(q(2), "Device:Q_NMOS_GDS", "IRF3205", FP_TO220, x0 + 114.3, y0, {"1": g, "2": led, "3": "GND"}),
    ]


BASE = dict(
    name="base",
    title="Luminaria - Placa da BASE (potencia)",
    comps=(
        canal("Q", 30.48, 81.28, 1, 1)
        + canal("F", 30.48, 132.08, 7, 4)
        + [
            # Bateria -> fusivel -> chave geral
            BORNE("J1", "BMS_P", 40.64, 195.58, "VBAT_BMS", "GND"),
            C("F1", "Device:Fuse", "5A retardo 5x20", FP_FUSE, 63.5, 195.58,
              {"1": "VBAT_BMS", "2": "VBAT_F"}),
            # Carregadores: XL4005 CC/CV (solar e USB-C PD), OU por diodo Schottky
            BORNE("J10", "CARGA_SOLAR", 40.64, 271.78, "SOLAR_CHG", "GND"),
            C("D2", "Device:D_Schottky", "SR560", FP_D_POT, 63.5, 266.7, {"1": "VBAT_F", "2": "SOLAR_CHG"}),
            BORNE("J11", "CARGA_USB", 96.52, 271.78, "USB_CHG", "GND"),
            C("D3", "Device:D_Schottky", "SR560", FP_D_POT, 119.38, 266.7, {"1": "VBAT_F", "2": "USB_CHG"}),
            BORNE("J3", "CHAVE_GERAL", 111.76, 195.58, "VBAT_SW", "VBAT_F"),
            BORNE("J4", "XL4016_IN", 134.62, 195.58, "VBAT_SW", "GND"),
            # 12 V dos LEDs e 3,3 V do ESP32
            BORNE("J5", "XL4016_OUT", 40.64, 233.68, "GND", "+12V"),
            C("C1", "Device:C_Polarized", "470u 25V", FP_CP10, 60.96, 233.68, {"1": "+12V", "2": "GND"}),
            BORNE("J6", "STEPDOWN_3V3", 88.9, 233.68, "GND", "GND", "+3V3", "VBAT_SW"),
            # Divisor da bateria: 16,8 V -> 2,19 V, ~15 uA, so com a chave ligada
            R("R13", "1M", 170.18, 233.68, "VBAT_SW", "VBAT_SENSE"),
            R("R14", "150k", 182.88, 233.68, "VBAT_SENSE", "GND"),
            CAP("C2", "100n", 195.58, 233.68, "VBAT_SENSE"),
            # Deteccao de carregador (24 V -> 2,18 V)
            R("R15", "100k", 254.0, 76.2, "USB_CHG", "USB_DET"),
            R("R16", "10k", 266.7, 76.2, "USB_DET", "GND"),
            CAP("C3", "100n", 279.4, 76.2, "USB_DET"),
            R("R17", "100k", 254.0, 111.76, "SOLAR_CHG", "SOLAR_DET"),
            R("R18", "10k", 266.7, 111.76, "SOLAR_DET", "GND"),
            CAP("C4", "100n", 279.4, 111.76, "SOLAR_DET"),
            # Saidas
            BORNE("J8", "FITA_CCT", 228.6, 142.24, "+12V", "LED_F-", "LED_Q-"),
            BORNE("J9", "CABO_IHM", 292.1, 147.32, *CABO),
        ]
    ),
    flags=[("+12V", 228.6, 185.42), ("GND", 241.3, 185.42), ("+3V3", 254.0, 185.42)],
    notes=[
        (25.4, 45.72, 2.5, "DRIVERS DOS LEDs - PWM 1 kHz"),
        (25.4, 50.8, 1.5, "Nao inversor: ESP32 travado, em boot ou cabo solto = LED APAGADO"),
        (25.4, 55.88, 1.5, "PWM -> BC547 -> BC557 -> gate 0/12 V -> IRF3205 (nao e logic level) no lado do GND da fita"),
        (25.4, 66.04, 2, "Canal QUENTE"),
        (25.4, 116.84, 2, "Canal FRIO"),
        (25.4, 170.18, 2.5, "BATERIA, FUSIVEL E CHAVE GERAL"),
        (25.4, 175.26, 1.5, "Carregadores ligam antes da chave: carrega com a luminaria desligada"),
        (25.4, 254.0, 2.5, "CARREGADORES (XL4005 CC/CV)"),
        (25.4, 259.08, 1.5, "Ajustar cada XL4005 em 16,8 V (sem carga) e no maximo 3 A. D2/D3 impedem a bateria de voltar para o modulo e o painel"),
        (25.4, 213.36, 2.5, "12 V DOS LEDs E 3,3 V DO ESP32"),
        (25.4, 218.44, 1.5, "J6: step-down XL4005 ajustado em 3,30 V ANTES de ligar o cabo da IHM"),
        (165.1, 213.36, 2.5, "LEITURA DA BATERIA"),
        (165.1, 218.44, 1.5, "Depois da chave geral: 0 A desligada, ~15 uA ligada"),
        (215.9, 45.72, 2.5, "DETECCAO DE CARREGADOR"),
        (215.9, 50.8, 1.5, "Le a saida de cada XL4005 (antes do diodo): 16,8 V -> 1,53 V no ADC1"),
        (215.9, 55.88, 1.5, "Tensao presente = aquela fonte esta ligada e carregando"),
        (271.78, 170.18, 1.5, "J9 -> cabo para a IHM (mesma pinagem nas duas placas)"),
    ],
)


# ----------------------------------------------------------------- IHM --
ESP = {
    # Lado esquerdo (pinos 1-19, antena para cima). Ordem escolhida para casar com o cabo
    # e o encoder sem cruzar trilhas na face simples.
    "1": "+3V3", "2": None, "3": "USB_DET_ADC", "4": "SOLAR_DET_ADC", "5": "VBAT_ADC",
    "6": "LDR_ADC", "7": "PWM_Q", "8": "PWM_F", "9": "ENC_A", "10": "ENC_B",
    "11": "ENC_SW", "12": None, "13": None, "14": "GND", "15": "BTN_MAX",
    "16": None, "17": None, "18": None, "19": None,  # 5V nao usado: alimentacao entra em 3V3
    # Lado direito (pinos 20-38). GND_D = GND do lado direito, unido ao GND pelo proprio DevKit.
    "20": "GND_D", "21": "TFT_SCK", "22": "TFT_MOSI", "23": None, "24": None,
    "25": "TFT_RES", "26": "GND_D", "27": "TFT_DC", "28": "TFT_BLK", "29": None,
    "30": "TOUCH_UP", "31": "TOUCH_DOWN", "32": "BUZZER", "33": None, "34": None,
    "35": None, "36": None, "37": None, "38": None,
}

IHM = dict(
    name="ihm",
    title="Luminaria - Placa da IHM (ESP32 e controles)",
    comps=[
        C("U1", "luminaria:ESP32_DevKitC_38", "ESP32-DevKitC-38 (WROOM-32, CP2102)",
          "luminaria:ESP32_DevKitC_38_P25.4mm", 127.0, 116.84, ESP),
        BORNE("J1", "CABO_BASE", 50.8, 101.6, *CABO),
        C("C1", "Device:C_Polarized", "100u 10V", FP_CP8, 50.8, 165.1, {"1": "+3V3", "2": "GND_D"}),
        CAP("C2", "100n", 63.5, 165.1, "+3V3", "GND_D"),
        # Entradas analogicas vindas do cabo (resistor serie de protecao)
        R("R1", "1k", 30.48, 213.36, "VBAT_SENSE", "VBAT_ADC"),
        CAP("C3", "100n", 43.18, 213.36, "VBAT_ADC", "GND_D"),
        R("R2", "1k", 58.42, 213.36, "USB_DET", "USB_DET_ADC"),
        R("R3", "1k", 71.12, 213.36, "SOLAR_DET", "SOLAR_DET_ADC"),
        # LDR (fora da placa) + resistor fixo
        BARRA("J8", "LDR", 96.52, 213.36, "+3V3", "LDR_ADC"),
        R("R4", "10k", 109.22, 213.36, "LDR_ADC", "GND_D"),
        CAP("C4", "100n", 121.92, 213.36, "LDR_ADC", "GND_D"),
        # Buzzer (ativo ou passivo) com transistor
        C("BZ1", "Device:Buzzer", "Buzzer passivo", FP_BUZZER, 157.48, 198.12, {"1": "+3V3", "2": "BZ_N"}),
        C("D1", "Device:D", "1N4007", FP_D, 175.26, 190.5, {"1": "+3V3", "2": "BZ_N"}),
        R("R5", "1k", 190.5, 215.9, "BUZZER", "BZ_B"),
        R("R6", "10k", 203.2, 215.9, "BZ_B", "GND_D"),
        C("Q1", "Device:Q_NPN_CBE", "BC547", FP_TO92, 218.44, 210.82, {"1": "BZ_N", "2": "BZ_B", "3": "GND_D"}),
        # Perifericos
        BARRA("J2", "TFT_ST7789_240x240", 203.2, 71.12,
              "GND_D", "+3V3", "TFT_SCK", "TFT_MOSI", "TFT_RES", "TFT_DC", "TFT_BLK"),
        BARRA("J3", "KY-040", 203.2, 104.14, "ENC_A", "ENC_B", "ENC_SW", "+3V3", "GND"),
        BARRA("J4", "TOUCH_MAIS", 203.2, 129.54, "GND_D", "TOUCH_UP", "+3V3"),
        BARRA("J5", "TOUCH_MENOS", 203.2, 149.86, "GND_D", "TOUCH_DOWN", "+3V3"),
        C("SW1", "Switch:SW_Push", "BTN_MAX (interno)", FP_SW, 254.0, 66.04, {"1": "BTN_MAX", "2": "GND"}),
    ],
    flags=[("GND", 88.9, 165.1), ("GND_D", 101.6, 165.1)],
    notes=[
        (25.4, 45.72, 2.5, "IHM - ESP32 DevKitC 38 pinos em barra femea"),
        (25.4, 50.8, 1.5, "Fileiras a 25,4 mm. Alimentacao entra direto no pino 3V3 (pino 5V livre)"),
        (25.4, 55.88, 1.5, "Para gravar pelo USB, deixe a chave geral DESLIGADA"),
        (25.4, 147.32, 2.5, "ALIMENTACAO 3,3 V"),
        (25.4, 190.5, 2.5, "ENTRADAS ANALOGICAS"),
        (25.4, 195.58, 1.5, "So ADC1 (GPIO34/35/36/39): funciona com WiFi ligado"),
        (93.98, 200.66, 1.5, "LDR fora da placa, numa janela da caixa"),
        (147.32, 177.8, 2.5, "BUZZER"),
        (147.32, 182.88, 1.5, "Silencioso no boot (R6). D1 protege o BC547"),
        (190.5, 45.72, 2.5, "PERIFERICOS (todos em 3,3 V)"),
        (190.5, 50.8, 1.5, "Ordem dos pinos olhando o modulo de frente"),
        (241.3, 124.46, 1.5, "TFT: SPI pela matriz de GPIO (SCK=23 MOSI=22), sem CS"),
        (241.3, 129.54, 1.5, "TFT_BLK no GPIO18 com PWM. GND_D = GND (unido dentro do DevKit)"),
        (241.3, 134.62, 1.5, "KY-040: CLK/DT com pull-up no modulo; SW usa INPUT_PULLUP"),
        (241.3, 139.7, 1.5, "TTP223: saida ativa em nivel alto (padrao)"),
    ],
)

BOARDS = [BASE, IHM]
