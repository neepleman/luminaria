# Luminária: roteiro de testes

Objetivo: provar cada parte do hardware **isoladamente**, do mais simples ao mais completo. Se algo falhar, a falha fica restrita ao que foi ligado por último.

Regras para todas as fases:

1. **Uma coisa de cada vez.** Só passe para o próximo passo com o atual aprovado.
2. **Primeiro sem energia, depois com corrente limitada.** Se tiver fonte de bancada, use 15 V com limite de 200 mA nas fases 0 a 2. Se for usar a bateria, troque o fusível de 5 A por um de **1 A** até o fim da fase 1.
3. **Anote os valores medidos** na tabela de registro no fim deste arquivo. Eles viram dados do software: calibração, consumo e autonomia.
4. Os testes com o ESP32 usam o firmware de bancada (`src/bancada`). Ele usa os mesmos módulos (`lib/Luminaria`) do firmware final, então o código testado aqui é o que vai para o produto.

Referências usadas abaixo:

- **Base, J9 (cabo):** 1 = +3V3, 2 = USB_DET, 3 = SOLAR_DET, 4 = VBAT_SENSE, 5 = PWM_Q, 6 = PWM_F, 7 e 8 = GND.
- **IHM, J1:** mesma ordem do J9.
- **Barra do DevKit na IHM:** o pino 1 é o furo quadrado. A fileira esquerda tem os pinos 1 a 19, de cima (lado da antena) para baixo. A direita tem os pinos 20 a 38, também de cima para baixo.
- **Pinos de GND da barra:** 14, 20 e 26.
- **IRF3205 (Q3 quente, Q6 frio):** gate = pino do furo quadrado, dreno = meio, fonte = o outro.

---

## Fase 0: sem energia (multímetro)

### 0.1 Inspeção visual (as duas placas)

- [ ] Pontes de solda entre pads vizinhos, principalmente nas barras do DevKit e nos TO-92.
- [ ] Soldas frias (foscas, em forma de bolinha).
- [ ] Polaridade:
  - C1 da base (470 µF) e C1 da IHM (100 µF): o + vai no furo quadrado;
  - D2 e D3 (SR560) e D1 da IHM (1N4007): a faixa vai do lado K;
  - buzzer: + no furo marcado.
- [ ] Transistores na posição da serigrafia: BC547 em Q1/Q4 (base) e Q1 (IHM); BC557 em Q2/Q5.
- [ ] Jumpers W presentes e sem encostar em outros pads.
- [ ] Nenhum resto de cobre entre trilhas e malha (passe a ponta do multímetro ou uma lupa).

### 0.2 Resistências da base

Faça as medidas com a chave geral desligada e sem nada nos bornes: sem bateria, sem módulos ligados, sem cabo e sem fita.

Com os módulos (XL4016, step-downs) já ligados, os valores mudam um pouco; está indicado na coluna "esperado".

Nas medidas de pinos de sinal, coloque a ponta **vermelha no GND** e a preta no pino. Assim a junção dos transistores não conduz e não distorce a leitura.

| # | Entre | Esperado | Se der errado |
|---|---|---|---|
| B1 | J1 pino 1 e GND | aberto (OL) | curto no caminho da bateria |
| B2 | J4 pino 1 (VBAT_SW) e GND | aberto, ou subindo devagar com módulos ligados | curto em VBAT_SW |
| B3 | J8 pino 1 (+12 V) e GND | sobe devagar (C1 carregando) até aberto | C1 invertido ou curto |
| B4 | J9 pino 1 (+3V3) e GND | não pode ser 0 Ω | curto no 3,3 V |
| B5 | J9 pino 5 e GND | ≈ 11 kΩ (R1 + R2) | R1/R2 errados ou sem solda |
| B6 | J9 pino 6 e GND | ≈ 11 kΩ (R7 + R8) | idem, canal frio |
| B7 | gate do Q3 e GND | ≈ 1 kΩ (R6) | R6 sem solda: o gate fica solto |
| B8 | gate do Q6 e GND | ≈ 1 kΩ (R12) | idem |
| B9 | J9 pino 4 e GND | 130 a 150 kΩ | divisor da bateria |
| B10 | J9 pino 2 e GND | ≈ 10 kΩ | divisor do USB |
| B11 | J9 pino 3 e GND | ≈ 10 kΩ | divisor solar |
| B12 | fonte do Q3 / Q6 e GND | 0 Ω | malha ou jumper de GND aberto |

### 0.3 Continuidade da IHM

Faça as medidas **sem o DevKit encaixado** e com o cabo desligado.

| # | Entre | Esperado |
|---|---|---|
| I1 | J1 pino 1 e barra pino 1 (3V3) | 0 Ω |
| I2 | J1 pinos 7/8 e barra pinos 14, 20, 26 | 0 Ω |
| I3 | J1 pino 2 e barra pino 3 (GPIO36) | ≈ 1 kΩ (R2) |
| I4 | J1 pino 3 e barra pino 4 (GPIO39) | ≈ 1 kΩ (R3) |
| I5 | J1 pino 4 e barra pino 5 (GPIO34) | ≈ 1 kΩ (R1) |
| I6 | J1 pino 5 e barra pino 7 (GPIO32) | 0 Ω |
| I7 | J1 pino 6 e barra pino 8 (GPIO33) | 0 Ω |
| I8 | barra pino 6 (GPIO35, LDR) e GND | ≈ 10 kΩ (R4) |
| I9 | barra pino 32 (GPIO4, buzzer) e GND (vermelha no GND) | ≈ 11 kΩ (R5 + R6) |
| I10 | barra pino 1 (3V3) e GND | não pode ser 0 Ω |
| I11 | cada pino de sinal da barra e os vizinhos | aberto (sem pontes) |

---

## Fase 1: base sozinha (sem a IHM)

Condições: sem cabo da IHM, sem fita e sem carregadores. Fonte de bancada de 15 V limitada em 200 mA, ou a bateria com fusível de 1 A.

| # | Passo | Esperado |
|---|---|---|
| 1.1 | Alimente J1 com a chave **desligada** | consumo ≈ 0 mA; tensão da fonte no pino de baixo do F1 |
| 1.2 | Ligue a chave | VBAT_SW (J4 pino 1) = tensão da fonte; consumo de 10 a 40 mA (módulos em vazio) |
| 1.3 | Meça J8 pino 1 | 12,0 V (ajuste o trimpot do XL4016 se precisar) |
| 1.4 | Meça J9 pino 1 e J9 pino 7 | **3,30 a 3,35 V**. Nunca acima de 3,6 V: ajuste antes de seguir |
| 1.5 | Meça J9 pino 4 | tensão da fonte ÷ 7,67 (15 V → 1,96 V) |
| 1.6 | Gate do Q3 com J9 pino 5 solto | 0 V |
| 1.7 | Fio de J9 pino 1 até J9 pino 5 | gate do Q3 ≈ 11 V (12 V dividido por R5/R6) |
| 1.8 | Repita 1.6 e 1.7 com J9 pino 6 e o gate do Q6 | 0 V e ≈ 11 V |

Só depois dos passos 1.6 a 1.8 aprovados, ligue a fita em J8. A fonte precisa aguentar a corrente das fitas: suba o limite, ou use a bateria com o fusível de 5 A.

| # | Passo | Esperado |
|---|---|---|
| 1.9 | Fita ligada, pinos 5 e 6 soltos | fitas apagadas |
| 1.10 | Fio de +3V3 no pino 5 | fita **quente** acesa no máximo; Q3 frio ou morno após 1 min |
| 1.11 | Fio de +3V3 no pino 6 | fita **fria** acesa no máximo; Q6 frio ou morno |

Para os carregadores, regule cada XL4005 em 16,8 V e 2 a 3 A **antes** de ligar na placa.

| # | Passo | Esperado |
|---|---|---|
| 1.12 | Carregador USB em J11, ligado | J9 pino 2 ≈ 1,53 V |
| 1.13 | Carregador solar em J10, ligado | J9 pino 3 ≈ 1,53 V |
| 1.14 | Carregador desligado, bateria ligada | 0 V nos bornes J10/J11 (o diodo bloqueia) |
| 1.15 | Chave geral desligada, carregador ligado | a bateria carrega mesmo assim; corrente de carga não passa do ajuste |

---

## Fase 2: IHM sozinha, alimentada pelo USB

Condições: **cabo da base desligado.** O DevKit encaixado, com a antena para o lado marcado ANTENA, e o USB no computador. Tudo na IHM funciona com os 3,3 V do próprio DevKit.

Grave o firmware de bancada (veja o `README.md`) e abra o monitor serial em 115200.

| # | Comando / ação | Esperado |
|---|---|---|
| 2.1 | Ligar | menu na serial, dois bips ("ok") e "BANCADA" no display |
| 2.2 | `info` | versão e fatores de calibração (7,6667 / 11 / 11 na primeira vez) |
| 2.3 | `bz` | bip, ok, erro, alerta e uma varredura de frequência |
| 2.4 | `tela` | faixas vermelho, verde, azul, branco, preto; borda amarela; o backlight apaga e volta devagar |
| 2.5 | `ent`, girando o encoder **um clique** | `passos` muda 4 (ou 2); `cliques` muda 1. Horário = positivo |
| 2.6 | `ent`, botão do encoder, MAX, touch + e touch − | cada um vai a 1 enquanto apertado; bip curto ao soltar, bip longo ao segurar |
| 2.7 | `med`, cobrindo e iluminando o LDR | LDR baixa no escuro e sobe com luz. BAT/USB/SOLAR ≈ 0 (cabo desligado) |
| 2.8 | `cru 512`, medindo J1 pinos 5 e 6 com o multímetro em DC | ≈ 1,65 V nos dois (PWM em 50 %). `0` volta para 0 V |

Se algo falhar nesta fase:

- **Display preto, com o backlight aceso:** troque `SPI_MODE3` por `SPI_MODE2` em `Tela.cpp`. Confira também a ordem dos fios SCK/SDA (SDA = MOSI).
- **Cores invertidas (o branco aparece preto):** acrescente `tft_.invertDisplay(false)` em `Tela::begin()`.
- **Encoder conta 2 por clique, ou meio clique:** ajuste `ENC_PASSOS_POR_CLIQUE` em `Config.h`.
- **Encoder com sentido trocado:** troque `ENC_A` e `ENC_B` em `Pinos.h`.
- **Touch invertido (fica 1 sem tocar):** o TTP223 está em modo "ativo baixo". Desfaça a ponte A no módulo, ou inverta `ATIVO_ALTO` em `Entradas.cpp`.

---

## Fase 3: integração (base + IHM + fitas)

Condições: a fase 1 e a fase 2 aprovadas. Ligue o cabo entre J9 e J1, primeiro **sem o USB**.

**Antes de ligar o cabo:** faça o teste do cabo sem energia de `hardware/CABOS.md` (continuidade das 16 vias e isolação do +12V contra GND, +3V3 e sinais). Um +12V encostado numa via de sinal queima o ESP32 na hora.

| # | Passo | Esperado |
|---|---|---|
| 3.1 | Chave geral ligada | a IHM liga pela base (bips e "BANCADA"); as fitas **não piscam** ao ligar |
| 3.2 | Display | mostra BAT ≈ tensão da bateria, USB/SOL "nao" |
| 3.3 | Ligue o USB e abra a serial | o menu responde (veja a nota sobre o USB abaixo) |
| 3.4 | `med` e multímetro na bateria (depois da chave, em J4 pino 1) | BAT perto do multímetro (±3 %) |
| 3.5 | `cv 15.87` (use a tensão do multímetro) | `info` mostra o novo fator; `med` passa a bater com o multímetro |
| 3.6 | Carregadores ligados: `med` | USB/SOLAR "LIGADO" e tensão perto de 16,8 V; calibre com `cu` e `cs` se precisar |
| 3.7 | `q 10`, `q 50`, `q 100`, depois `f 10`, `f 50`, `f 100` | brilho crescente, sem piscar nem chiar |
| 3.8 | `rampa` | subida e descida suaves; a mistura passa do quente ao frio |
| 3.9 | Corrente da bateria em `q 100`, `f 100` e `l 100 50` | anote na tabela (base para a autonomia) |
| 3.10 | `stress 10` | dez minutos com as duas fitas no máximo. IRF3205 mornos, XL4016 morno, nenhum cheiro, BAT estável |
| 3.11 | Desligar e ligar a chave várias vezes | sem piscada da fita e sem bip no boot (só o "ok" do firmware) |

**Nota sobre o USB com a base ligada:**
- Os 3,3 V da base e os do regulador do DevKit ficam em paralelo. Isso é aceitável **se o step-down estiver entre 3,30 e 3,35 V**, conferido no passo 1.4: o regulador do DevKit não puxa corrente de volta.
- Durante os testes pode deixar os dois. Para só gravar, prefira a chave geral desligada.

**Se uma fita não acender na fase 3, mas acendeu na fase 1:** o problema está no caminho do PWM, ou seja, no cabo ou nos pinos 5 e 6. Use `cru 512` e meça a tensão média no gate: ≈ 5,4 V.

---

## Fase 4: passagem para o software

Os módulos testados aqui ficam como estão. O firmware final é construído em camadas. Cada camada usa só o que já foi validado e tem um teste próprio antes da próxima.

1. **Liga/desliga e brilho:**
   - encoder e touch ajustam o brilho e a mistura (`Entradas` + `Leds`);
   - o botão MAX leva ao máximo;
   - o último brilho e a mistura ficam salvos com `Preferences`, como a calibração.
2. **Tela de status:** brilho, mistura, bateria em % (`Medidas::percentual`), ícone de carregador.
3. **Economia:** apagar o display após um tempo sem uso, acordar com qualquer entrada (`Tela::brilho`).
4. **Bateria:**
   - aviso em `VBAT_BAIXA` (tela + `Buzzer::alerta`);
   - redução do brilho em `VBAT_CRITICA`, antes do BMS cortar;
   - valores em `Config.h`.
5. **Carga:** "carregando" ou "carga completa" pela detecção dos carregadores e pela tensão da bateria.
6. **Extras, se pedidos:** brilho automático pelo LDR, Wi-Fi/app.

---

## Registro

| Item | Valor medido | Data |
|---|---|---|
| Tensão do step-down 3,3 V (passo 1.4) | | |
| Tensão do XL4016 (passo 1.3) | | |
| Gate ligado Q3 / Q6 (passo 1.7/1.8) | | |
| Consumo da base em vazio (1.2) | | |
| Consumo com IHM, display aceso, fitas apagadas | | |
| Passos por clique do encoder (2.5) | | |
| Fator de calibração da bateria (3.5) | | |
| Corrente da bateria, quente 100 % (3.9) | | |
| Corrente da bateria, frio 100 % (3.9) | | |
| Corrente da bateria, misto 100 % (3.9) | | |
| Temperatura dos IRF3205 após o stress (3.10) | | |
| Corrente de carga USB / solar | | |
