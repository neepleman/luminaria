"""Gera o simbolo e o footprint do ESP32 DevKitC de 38 pinos (biblioteca 'luminaria')."""
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(AQUI, "..", "lib")

# Pinagem oficial do ESP32-DevKitC V4 (clones de 38 pinos com CP2102 seguem a mesma)
ESQ = ["3V3", "EN", "IO36/VP", "IO39/VN", "IO34", "IO35", "IO32", "IO33", "IO25", "IO26",
       "IO27", "IO14", "IO12", "GND", "IO13", "SD2", "SD3", "CMD", "5V"]
DIR = ["GND", "IO23", "IO22/SCL", "IO1/TX", "IO3/RX", "IO21/SDA", "GND", "IO19", "IO18",
       "IO5", "IO17", "IO16", "IO4", "IO0/BOOT", "IO2", "IO15", "SD1", "SD0", "CLK"]
SO_ENTRADA = {"IO36/VP", "IO39/VN", "IO34", "IO35", "EN"}

ESPACAMENTO = 25.4  # distancia entre as fileiras de pinos (mm) - MEDIR no DevKit real


def tipo(nome):
    if nome == "3V3":
        return "power_out"
    if nome in ("GND", "5V"):
        return "power_in"
    if nome in SO_ENTRADA:
        return "input"
    return "bidirectional"


def simbolo():
    pins = []
    for i, nome in enumerate(ESQ):
        y = 22.86 - 2.54 * i
        pins.append((str(i + 1), nome, -17.78, y, 0))
    for i, nome in enumerate(DIR):
        y = 22.86 - 2.54 * i
        pins.append((str(i + 20), nome, 17.78, y, 180))
    fx = '(effects (font (size 1.27 1.27)))'
    linhas = []
    for num, nome, x, y, a in pins:
        linhas.append(
            f'      (pin {tipo(nome)} line (at {x:g} {y:g} {a}) (length 5.08)\n'
            f'        (name "{nome}" {fx})\n        (number "{num}" {fx}))')
    return f'''(kicad_symbol_lib (version 20220914) (generator luminaria_gen)
  (symbol "ESP32_DevKitC_38" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 27.94 0) {fx})
    (property "Value" "ESP32_DevKitC_38" (at 0 -27.94 0) {fx})
    (property "Footprint" "luminaria:ESP32_DevKitC_38_P25.4mm" (at 0 -30.48 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "https://docs.espressif.com/projects/esp-idf/en/stable/esp32/hw-reference/esp32/get-started-devkitc.html" (at 0 -33.02 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "ESP32_DevKitC_38_0_1"
      (rectangle (start -12.7 25.4) (end 12.7 -25.4) (stroke (width 0.254) (type default)) (fill (type background)))
      (text "ANTENA" (at 0 22.86 0) (effects (font (size 1.27 1.27))))
    )
    (symbol "ESP32_DevKitC_38_1_1"
{chr(10).join(linhas)}
    )
  )
)
'''


def footprint():
    pads = []
    for i in range(19):
        y = 2.54 * i
        pads.append((str(i + 1), 0.0, y))
        pads.append((str(i + 20), ESPACAMENTO, y))
    s = []
    for num, x, y in pads:
        forma = "rect" if num == "1" else "circle"
        s.append(f'  (pad "{num}" thru_hole {forma} (at {x:g} {y:g}) (size 2 2) (drill 1) '
                 f'(layers "*.Cu" "*.Mask"))')
    # Contorno aproximado do DevKitC (55 x 28 mm), antena para cima (lado do pino 1)
    x0, x1 = -1.25, ESPACAMENTO + 1.25
    y0, y1 = -8.0, 2.54 * 18 + 3.0
    linha = lambda a, b, c, d, l, w: (f'  (fp_line (start {a:g} {b:g}) (end {c:g} {d:g}) '
                                     f'(stroke (width {w}) (type solid)) (layer "{l}"))')
    ret = lambda l, w, e=0: [linha(x0 - e, y0 - e, x1 + e, y0 - e, l, w), linha(x1 + e, y0 - e, x1 + e, y1 + e, l, w),
                             linha(x1 + e, y1 + e, x0 - e, y1 + e, l, w), linha(x0 - e, y1 + e, x0 - e, y0 - e, l, w)]
    cx = ESPACAMENTO / 2
    return f'''(footprint "ESP32_DevKitC_38_P25.4mm" (version 20221018) (generator luminaria_gen)
  (layer "F.Cu")
  (descr "ESP32 DevKitC 38 pinos em 2 barras femea 1x19, fileiras a {ESPACAMENTO} mm")
  (attr through_hole)
  (fp_text reference "REF**" (at {cx:g} {y0 - 2:g}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "ESP32_DevKitC_38" (at {cx:g} {y1 + 2:g}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text user "ANTENA" (at {cx:g} {y0 + 3:g}) (layer "F.SilkS") (effects (font (size 1.5 1.5) (thickness 0.2))))
  (fp_text user "USB" (at {cx:g} {y1 - 2:g}) (layer "F.SilkS") (effects (font (size 1.5 1.5) (thickness 0.2))))
{chr(10).join(ret("F.SilkS", 0.15))}
{chr(10).join(ret("F.CrtYd", 0.05, 0.5))}
{chr(10).join(ret("F.Fab", 0.1))}
{chr(10).join(s)}
  (model "${{KICAD7_3DMODEL_DIR}}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x19_P2.54mm_Vertical.wrl"
    (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
  (model "${{KICAD7_3DMODEL_DIR}}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x19_P2.54mm_Vertical.wrl"
    (offset (xyz {ESPACAMENTO} 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
)
'''


if __name__ == "__main__":
    with open(os.path.join(LIB, "luminaria.kicad_sym"), "w") as f:
        f.write(simbolo())
    with open(os.path.join(LIB, "luminaria.pretty", "ESP32_DevKitC_38_P25.4mm.kicad_mod"), "w") as f:
        f.write(footprint())
    print("biblioteca gerada")
