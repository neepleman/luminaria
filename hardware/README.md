# Hardware da Luminária

Duas placas ligadas por um cabo de 8 vias:

| Placa | Onde fica | O que tem |
|---|---|---|
| `base/` | Caixa das baterias | Fusível, chave geral, drivers PWM das fitas (quente/frio, IRF3205), step-down 3,3 V, leitura da bateria, detecção de USB-C/solar |
| `ihm/` | Altura do operador | ESP32 DevKitC 38 pinos, display IPS 240x240 ST7789 (SPI), KY-040, 2× TTP223, LDR, buzzer, botão interno |

## Cabo entre as placas (J4 na base, J1 na IHM)

| Pino | Sinal |
|---|---|
| 1 | +3V3 (do step-down da base) |
| 2 | GND |
| 3 | PWM_Q (fita quente) |
| 4 | PWM_F (fita fria) |
| 5 | VBAT_SENSE (bateria ÷ 7,67, divisor 1M/150k) |
| 6 | USB_DET (entrada USB-C ÷ 11, chega no GPIO36) |
| 7 | SOLAR_DET (painel solar ÷ 11, chega no GPIO39) |
| 8 | GND |

## Mapa de pinos do ESP32

| GPIO | Função | GPIO | Função |
|---|---|---|---|
| 25 | PWM_Q (fita quente) | 18 | TFT SCK |
| 26 | PWM_F (fita fria) | 23 | TFT MOSI (SDA) |
| 32 | Encoder CLK | 21 | TFT DC |
| 33 | Encoder DT | 22 | TFT RES |
| 27 | Encoder SW | 19 | TFT BLK (PWM do backlight) |
| 16 | Touch + | 4 | Buzzer |
| 17 | Touch − | 13 | Botão MAX (interno) |
| 34 | LDR | 35 | Bateria |
| 36 | Detecção USB-C | 39 | Detecção solar |
| 14, 5 | Expansão (J7) | 0 | Botão BOOT do DevKit (livre após o boot) |

## Notas para a programação

- PWM dos LEDs em 1 kHz, 10 bits, com correção de gama.
- Apagar o display (backlight no GPIO19) após um tempo sem uso.
- Guardar o último brilho e a temperatura de cor na memória (Preferences) e restaurar ao ligar.
- Bateria baixa: reduzir o brilho e avisar (tela e buzzer) antes de o BMS cortar.
- Indicar carregador conectado (USB-C e/ou solar) e "carregando"/"carga completa" pela tensão da bateria.
- Para gravar pelo USB, deixar a chave geral desligada.

## Como gerar

O circuito é definido em `gen/design.py` (fonte única). Os arquivos KiCad são gerados a partir dele:

```bash
cd hardware/gen
python3 gen_lib.py        # símbolo e footprint do DevKit
python3 gen_sch.py        # esquemáticos
python3 check_netlist.py  # confere se a netlist do KiCad bate com design.py
```

Não edite os `.kicad_sch` à mão sem também atualizar `design.py`, senão a próxima geração apaga a edição.
