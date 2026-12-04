# Hardware da Luminária

Duas placas ligadas por um cabo de 8 vias:

| Placa | Onde fica | O que tem |
|---|---|---|
| `base/` | Caixa das baterias | Drivers PWM das fitas (quente/frio), 7805 para o ESP32, divisor de tensão da bateria |
| `ihm/` | Altura do operador | ESP32 DevKitC 38 pinos, OLED, KY-040, 2× TTP223, módulo LDR, botão interno |

## Cabo entre as placas (J4 na base, J1 na IHM)

| Pino | Sinal |
|---|---|
| 1 | +5V |
| 2 | GND |
| 3 | PWM_Q (fita quente) |
| 4 | PWM_F (fita fria) |
| 5 | VBAT_SENSE (bateria ÷ 7,67) |
| 6 | AUX1 (reserva, chega no GPIO36) |
| 7 | AUX2 (reserva, chega no GPIO39) |
| 8 | GND |

## Mapa de pinos do ESP32

| GPIO | Função | GPIO | Função |
|---|---|---|---|
| 25 | PWM_Q | 21 | I2C SDA (OLED) |
| 26 | PWM_F | 22 | I2C SCL (OLED) |
| 32 | Encoder CLK | 16 | Touch + |
| 33 | Encoder DT | 17 | Touch − |
| 27 | Encoder SW | 18 | Botão MAX (interno) |
| 34 | LDR (AO) | 35 | Bateria |
| 36 | AUX1 | 39 | AUX2 |
| 19, 23 | Expansão (J7) | | |

## Como gerar

O circuito é definido em `gen/design.py` (fonte única). Os arquivos KiCad são gerados a partir dele:

```bash
cd hardware/gen
python3 gen_lib.py        # símbolo e footprint do DevKit
python3 gen_sch.py        # esquemáticos
python3 check_netlist.py  # confere se a netlist do KiCad bate com design.py
```

Não edite os `.kicad_sch` à mão sem também atualizar `design.py`, senão a próxima geração apaga a edição.
