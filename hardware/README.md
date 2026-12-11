# Hardware da Luminária

Duas placas de face simples (cobre só embaixo, com malha de GND), ligadas por um cabo manga 16 × 20 AWG. As vias 1 a 8 levam os sinais da IHM; as vias 9 a 16 levam a potência das fitas e, na altura da IHM, são emendadas em dois PP 2 × 0,5 mm². Detalhes em [CABOS.md](CABOS.md).

| Placa | Onde fica | Tamanho | Jumpers | O que tem |
|---|---|---|---|---|
| `base/` | Caixa das baterias | 115,7 × 72,0 mm | 7 | Fusível, chave geral, entradas dos carregadores (solar e USB-C), drivers PWM das fitas (quente/frio, IRF3205), step-down 3,3 V, leitura da bateria e detecção dos carregadores |
| `ihm/` | Altura do operador | 83,2 × 84,2 mm | 4 | ESP32 DevKitC 38 pinos, display IPS 240x240 ST7789 (SPI), KY-040, 2× TTP223, LDR, buzzer passivo, botão interno |

![base](base/base-3d-iso.png)
![ihm](ihm/ihm-3d-iso.png)

## Arquivos de cada placa

| Arquivo | Para quê |
|---|---|
| `fabricacao/*-B_Cu.gbl` | Cobre (lado de baixo): **é este que vai para a fresa** |
| `fabricacao/*-Edge_Cuts.gm1` | Contorno da placa (recorte) |
| `fabricacao/*.drl` | Furos (Excellon, mm, formato decimal) |
| `fabricacao/*-F_Cu.gtl` | Mapa dos jumpers (fios por cima da placa). **Não fresar** |
| `fabricacao/*-F_Silkscreen.gto` | Serigrafia (referência para a montagem) |
| `*-guia-de-montagem.pdf` | **Montagem por etapas**: o que soldar em cada etapa e o teste a fazer antes de seguir |
| `*-montagem.pdf` | Vista de cima em tamanho real (1:1), preto e branco: posição dos componentes e dos jumpers (W1, W2…) |
| `*-cobre-vista-de-baixo.pdf` | Cobre espelhado, como se vê a placa virada |
| `*-trilhas.png`, `*-3d-*.png` | Imagens de conferência |
| `*.step` | Modelo 3D (abre no FreeCAD, Fusion etc.) |
| `*.kicad_pcb`, `*.kicad_sch` | Projeto KiCad 7 |

### FlatCAM

1. Abra `*-B_Cu.gbl`, `*-Edge_Cuts.gm1` e `*.drl`.
2. Como o cobre é do lado de baixo, espelhe os três no eixo X (*Tool → Double-Sided PCB* ou *Mirror*) em torno do mesmo ponto antes de gerar o G-code, ou siga o fluxo que você já usa para face de baixo.
3. O cobre tem **malha de GND**: use *Isolation Routing* no `B_Cu`. Uma passada basta. A malha fica 0,5 mm afastada das outras trilhas, e entre trilhas a folga mínima é 0,4 mm, então uma fresa V de 0,2 a 0,3 mm resolve. Áreas brancas no `*-trilhas.png` são cobre solto (sem ligação). Na isolação elas ficam como cobre isolado, sem problema.
4. Trilhas de sinal têm 0,8 mm; as de potência, de 1,5 a 2,5 mm. Os pads de GND ligam na malha por alívio térmico (raios de 0,8 mm), para facilitar a solda.
5. Os furos dos jumpers são de 0,9 mm. Os pads dos componentes seguem a biblioteca do KiCad.

### Jumpers

Os jumpers (W1, W2…) são fios por cima da placa, ligando duas ilhas de cobre. O mapa está em `*-montagem.pdf` e em `F_Cu`. Use fio rígido de cobre de 0,8 mm (AWG 20): ele passa no furo de 0,9 mm e aguenta a corrente dos que estão em GND (na base, quatro jumpers ligam partes da malha).

## Base

| Borne | Ligação |
|---|---|
| J1 `BMS_P` | Saída do BMS (P+, P−) |
| F1 | Fusível 5×20 mm, **5 A retardado**, porta-fusível de PCI aberto (passo 22,5 mm, conferir o seu) |
| J10 `CARGA_SOLAR` | Saída do XL4005 do painel solar |
| J11 `CARGA_USB` | Saída do XL4005 da entrada USB-C |
| J3 `CHAVE_GERAL` | Chave liga/desliga (corta o consumo; a carga continua com a chave desligada) |
| J4 / J5 | Entrada e saída do XL4016 (12 V das fitas) |
| J6 | Step-down de 3,3 V (XL4005): entrada `VBAT_SW`, saída `+3V3` |
| J8 `FITA_CCT` | Fita (pelas vias 9 a 16 do manga): +12 V, frio −, quente − |
| J9 | Cabo para a IHM (vias 1 a 8 do manga) |

**Carga (sem controlador dedicado):** cada XL4005 é ajustado em CC/CV, com **16,8 V** e corrente de **2 a 3 A**, ANTES de ser ligado à bateria. Os diodos D2/D3 (SR560, Schottky) impedem que a bateria alimente o step-down de volta e que um carregador alimente o outro. O BMS continua sendo a proteção final contra sobrecarga.

## Cabo entre as placas (J9 na base, J1 na IHM)

Vias 1 a 8 do manga, ligação 1:1. O mapa completo das 16 vias, as emendas e o teste do cabo estão em [CABOS.md](CABOS.md).

| Pino | Sinal |
|---|---|
| 1 | +3V3 (do step-down da base) |
| 2 | USB_DET (saída do carregador USB ÷ 11) |
| 3 | SOLAR_DET (saída do carregador solar ÷ 11) |
| 4 | VBAT_SENSE (bateria ÷ 7,67, divisor 1M/150k depois da chave geral) |
| 5 | PWM_Q (fita quente) |
| 6 | PWM_F (fita fria) |
| 7 | GND |
| 8 | GND |

## Mapa de pinos do ESP32

| GPIO | Função | GPIO | Função |
|---|---|---|---|
| 36 | Detecção USB-C (ADC) | 23 | TFT SCK |
| 39 | Detecção solar (ADC) | 22 | TFT MOSI (SDA) |
| 34 | Bateria (ADC) | 21 | TFT RES |
| 35 | LDR (ADC, mais luz = mais tensão) | 19 | TFT DC |
| 32 | PWM_Q (fita quente) | 18 | TFT BLK (PWM do backlight) |
| 33 | PWM_F (fita fria) | 17 | Touch + |
| 25 | Encoder CLK | 16 | Touch − |
| 26 | Encoder DT | 4 | Buzzer (passivo, use `ledcWriteTone`) |
| 27 | Encoder SW (INPUT_PULLUP) | 13 | Botão MAX interno (INPUT_PULLUP) |

O SPI do display vai pela matriz de GPIO (`SPI.begin(23 /*SCK*/, -1, 22 /*MOSI*/)`), sem CS (módulo 240x240 sem pino CS: use SPI modo 3).

## Notas para a programação

- PWM dos LEDs em 1 kHz, 10 bits, com correção de gama (o IRF3205 tem carga de gate alta; não subir a frequência).
- Apagar o display (backlight no GPIO18) após um tempo sem uso; acordar com encoder, touch ou botão.
- Guardar o último brilho e a temperatura de cor (Preferences) e restaurar ao ligar.
- Bateria baixa: reduzir o brilho e avisar (tela e buzzer) antes de o BMS cortar.
- Carregador conectado: USB_DET/SOLAR_DET acima de ~1 V. "Carregando" ou "carga completa" pela tensão da bateria (16,8 V = cheia).
- Para gravar pelo USB, deixe a chave geral desligada (o 3V3 da base não pode brigar com o do USB).

## Como gerar

O circuito é definido em `gen/design.py` (fonte única) e o posicionamento em `gen/placement.py`. Os arquivos KiCad são gerados a partir deles (KiCad 7; o roteador usa o Python do KiCad com numpy e scipy):

```bash
cd hardware/gen
python3 gen_lib.py        # símbolo e footprint do DevKit
python3 gen_sch.py        # esquemáticos
python3 check_netlist.py  # confere se a netlist do KiCad bate com design.py
python3 gen_pcb.py base   # posiciona e roteia (face simples + jumpers); leva alguns minutos
python3 cabos.py          # diagrama do cabeamento (../cabos.svg)
python3 junta_vias.py ../base/base.kicad_pcb   # une vias de jumper encostadas
python3 verifica_pcb.py base   # DRC
./exporta.sh base         # Gerber, Excellon, STEP e PDFs
python3 guia_montagem.py base && node imprime_pdf.js ../base/base-guia-de-montagem.html ../base/base-guia-de-montagem.pdf
```

Não edite os `.kicad_sch` à mão sem também atualizar `design.py`, senão a próxima geração apaga a edição. Os modelos 3D usados estão em `lib/3d`.
