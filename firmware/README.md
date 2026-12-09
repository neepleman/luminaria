# Firmware da Luminária

```
firmware/
├── TESTES.md              roteiro de testes do hardware (comece por aqui)
├── platformio.ini
├── lib/Luminaria/src/     módulos de hardware (usados nos testes E no firmware final)
│   ├── Pinos.h            mapa de pinos da IHM
│   ├── Config.h           constantes: divisores, limites da bateria, PWM, encoder
│   ├── Pwm.h              PWM compatível com o core ESP32 2.x e 3.x
│   ├── Leds.*             fitas quente/fria, gama, brilho + mistura
│   ├── Medidas.*          bateria, carregadores, LDR, calibração salva na memória
│   ├── Entradas.*         encoder (interrupção), botões e touch com debounce, clique e "segurar"
│   ├── Buzzer.*           sons sem travar o programa
│   └── Tela.*             ST7789 240x240 e backlight por PWM
└── src/bancada/bancada.ino   firmware de testes: menu pela serial
```

## Gravar o firmware de bancada

### PlatformIO (VS Code), recomendado

1. Abra a pasta `firmware` no VS Code com a extensão PlatformIO.
2. Rode **Upload** do ambiente `bancada`. O PlatformIO baixa sozinho o core ESP32 e as bibliotecas Adafruit.
3. Abra o **Monitor** (115200) e digite `?`.

Pela linha de comando:

```bash
cd firmware
pio run -e bancada -t upload
pio device monitor
```

### Arduino IDE

1. Copie a pasta `lib/Luminaria` para a pasta `libraries` do Arduino (em geral `Documentos/Arduino/libraries`).
2. Pelo gerenciador de bibliotecas, instale **Adafruit ST7735 and ST7789 Library** e **Adafruit GFX Library**.
3. Abra `src/bancada/bancada.ino` e escolha a placa **ESP32 Dev Module**.
4. Grave e abra o monitor serial em 115200.

Funciona com o core ESP32 2.x e 3.x.

## Comandos do firmware de bancada

| Comando | O que faz |
|---|---|
| `?` | menu |
| `info` | versão e fatores de calibração |
| `bz` | testa o buzzer |
| `tela`, `tb N` | tela de teste; backlight em N % |
| `ent` | encoder, botões e touch ao vivo |
| `med` | bateria, carregadores e LDR ao vivo |
| `q N`, `f N` | canal quente / frio em N % |
| `l B M` | brilho B % com mistura M (0 = quente, 100 = frio) |
| `cru N` | duty cru N/1023 nos dois canais (para medir com o multímetro) |
| `rampa` | sobe e desce cada canal e a mistura |
| `0` | apaga as fitas |
| `stress M` | as duas fitas a 100 % por M minutos |
| `cv V`, `cu V`, `cs V` | calibra bateria / USB / solar com a tensão do multímetro |
| `cz` | volta a calibração ao nominal |

Nos modos "ao vivo", qualquer tecla para.

## Situação

O código foi conferido contra os cabeçalhos do core ESP32 (2.0.17 e 3.0.7) e da biblioteca Adafruit. Ainda não foi compilado nem rodado num ESP32 real: o ambiente onde ele foi escrito não consegue baixar o compilador. A primeira compilação acontece na sua máquina. Se der erro, mande a mensagem completa.
