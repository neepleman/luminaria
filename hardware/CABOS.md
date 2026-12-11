# Cabeamento: base → IHM → fitas

Um único cabo **manga 16 × 20 AWG (Ø 10 mm)** sobe por dentro do tripé, da base até a altura da IHM.

- **Vias de sinal (1 a 8):** entram no borne J1 da IHM.
- **Vias de potência (9 a 16):** não entram na IHM. São emendadas em **dois cabos PP 2 × 0,5 mm²** que sobem até as fitas.
- **Step-down de 3,3 V:** fica na base (J6), como no projeto original. A IHM recebe +3V3 pronto pela via 1.
- **12 V:** nunca chega à IHM.

![cabeamento](cabos.png)

## Mapa das vias

Preencha a coluna "Cor" com o multímetro (continuidade) **antes de soldar qualquer coisa**: as cores dos mangas variam de fabricante para fabricante.

| Via | Sinal | Base | Em cima | Cor |
|---|---|---|---|---|
| 1 | +3V3 | J9.1 | IHM J1.1 | |
| 2 | USB_DET | J9.2 | IHM J1.2 | |
| 3 | SOLAR_DET | J9.3 | IHM J1.3 | |
| 4 | VBAT_SENSE | J9.4 | IHM J1.4 | |
| 5 | PWM_Q | J9.5 | IHM J1.5 | |
| 6 | PWM_F | J9.6 | IHM J1.6 | |
| 7 | GND | J9.7 | IHM J1.7 | |
| 8 | GND | J9.8 | IHM J1.8 | |
| 9 | +12V | J8.1 (rabicho) | PP A, condutor 1 | |
| 10 | +12V | J8.1 (rabicho) | PP A, condutor 1 | |
| 11 | LED_F− (frio) | J8.2 | PP A, condutor 2 | |
| 12 | LED_F− (frio) | J8.2 | PP A, condutor 2 | |
| 13 | +12V | J8.1 (rabicho) | PP B, condutor 1 | |
| 14 | +12V | J8.1 (rabicho) | PP B, condutor 1 | |
| 15 | LED_Q− (quente) | J8.3 | PP B, condutor 2 | |
| 16 | LED_Q− (quente) | J8.3 | PP B, condutor 2 | |

**Dicas para escolher as cores:**
- Reserve as cores mais óbvias para a potência: vermelho e afins para o +12V, preto para o GND (vias 7 e 8).
- Deixe as cores parecidas entre si (ex.: dois tons de cinza) para pares que são o **mesmo sinal**: 9/10, 11/12, 13/14, 15/16 e 7/8. Assim, uma troca entre elas não causa dano.

**Por que essa divisão:**
- Cada PP leva a ida (+12 V) e a volta (LED−) do **mesmo canal** lado a lado. A área do laço fica pequena, o que reduz o ruído do PWM nos outros fios e a indutância.
- Duas vias de 20 AWG em paralelo equivalem a ≈ 1 mm². Para 3 A por canal, a queda no manga fica em torno de 0,1 V por metro de cabo, ida e volta somadas. Exemplo: 2 m de tripé ≈ 0,2 V, menos de 2 % dos 12 V.
- As vias de GND (7 e 8) só levam a corrente da IHM, menos de 200 mA. A corrente das fitas volta pelas vias LED−, que vão direto para os drenos dos IRF3205, sem passar pela IHM.

## Lado da base

| Borne | O que entra |
|---|---|
| J9 (8 pinos) | Vias 1 a 8, cada uma com ponteira 0,5 mm² (ou estanhe levemente só a ponta) |
| J8.1 (+12V) | Um rabicho de **1,5 mm²**, de 8 a 10 cm. Na outra ponta, as vias 9, 10, 13 e 14 vão soldadas juntas e isoladas com termorretrátil |
| J8.2 (LED_F−) | Vias 11 + 12 torcidas, numa ponteira de **1,0 mm²** (ou ponteira dupla 2 × 0,5) |
| J8.3 (LED_Q−) | Vias 15 + 16 torcidas, numa ponteira de **1,0 mm²** (ou ponteira dupla 2 × 0,5) |

O borne MKDS 1,5 não aceita quatro fios de 20 AWG com segurança: por isso o rabicho em J8.1.

Não estanhe fios grossos para o borne de parafuso. A solda escoa com o tempo e o aperto afrouxa. Use ponteira.

Prenda o manga na caixa da base com abraçadeira ou prensa-cabo. Nenhum puxão pode chegar aos bornes.

## Na altura da IHM

1. **Abra a capa.** Retire de 15 a 20 cm da capa do manga, logo abaixo da caixa da IHM (ou dentro dela, se couber).
2. **Vias 1 a 8.** Corte no comprimento até J1 e ligue com ponteira 0,5 mm².
3. **Prepare os PP.** Separe as vias 9 a 16 em dois grupos: PP A (vias 9 a 12) e PP B (vias 13 a 16). Descasque de 15 a 20 mm de cada condutor dos PP.
4. **Faça as emendas.** Cada emenda une **duas vias do manga a um condutor do PP**:
   - Torça as duas vias juntas.
   - Encoste o condutor do PP em paralelo (emenda "lado a lado"), solde e cubra com termorretrátil individual.
   - Coloque o termorretrátil no fio **antes** de soldar.
5. **Escalone as emendas.** Desloque cada uma uns 2 cm da vizinha. Assim o feixe não engrossa num ponto só, o que importa dentro do tripé.
6. **Isole o conjunto.** Por cima de tudo, um termorretrátil maior (ou fita de autofusão), cobrindo do fim da capa do manga até o início da capa dos PP.
7. **Alivie a tração.** Prenda o manga e os dois PP (abraçadeira na estrutura ou na caixa) de forma que o peso dos cabos não fique nas emendas nem em J1.

| Emenda | Vias do manga | Condutor do PP |
|---|---|---|
| E1 | 9 + 10 (+12V) | PP A, condutor 1 |
| E2 | 11 + 12 (LED_F−) | PP A, condutor 2 |
| E3 | 13 + 14 (+12V) | PP B, condutor 1 |
| E4 | 15 + 16 (LED_Q−) | PP B, condutor 2 |

Marque os condutores dos PP com termorretrátil colorido ou fita nas duas pontas (ex.: vermelho no condutor de +12V). Os PP costumam ter duas cores parecidas.

## Na fita

| Pad da fita CCT | Ligação |
|---|---|
| V+ / 12V | PP A condutor 1 **e** PP B condutor 1 (os dois +12V juntos) |
| C / CW (branco frio) | PP A condutor 2 |
| W / WW (branco quente) | PP B condutor 2 |

Se as fitas fria e quente forem segmentos separados, leve o +12V de cada PP para o V+ do seu segmento.

## Teste do cabo antes de ligar (sem energia)

Faça com o cabo **solto dos dois lados**, depois de terminar emendas e ponteiras.

1. **Continuidade.** Cada via da base ao seu destino: J9.n ↔ fio que vai em J1.n. Os grupos de potência na fita: J8.1 ↔ V+, J8.2 ↔ C, J8.3 ↔ W. Esperado: < 1 Ω.
2. **Isolação.** Entre o grupo +12V e todas as outras vias (principalmente GND e +3V3), e entre LED_F− e LED_Q−. Esperado: aberto (OL).
3. **Isolação entre vias de sinal.** Entre vias de sinal vizinhas no feixe. Esperado: aberto.
4. **Com a fita ligada aos PP.** Meça a resistência J8.1 ↔ J8.2 e J8.1 ↔ J8.3. Não pode haver curto (< 10 Ω): a fita tem resistores em série com os LEDs. O multímetro no modo diodo não acende a fita de 12 V, então "aberto" aqui é normal. O teste de acender é o passo 3.7 do roteiro (`firmware/TESTES.md`).

## Limites e cuidados

- **Corrente da fita:**
  - Um condutor de 0,5 mm² (o PP) aguenta cerca de **3 A** contínuos. Se um canal da fita passar disso, troque o PP desse canal por um de 0,75 mm².
  - Ajuste o limite de corrente (CC) do XL4016 um pouco acima da corrente máxima das fitas. Ele vira a proteção do cabo.
- **Fusível da bateria:** a potência total das fitas, somada às perdas do XL4016 (≈ 90 %), precisa caber nos 5 A do fusível e no limite do BMS. Exemplo: 60 W em 12 V puxam ≈ 4,5 A de uma bateria a 14,8 V. Se for perto disso, limite no firmware a mistura a ≤ 100 % somando os dois canais (potência constante).
- **Ruído do PWM na medida da bateria:**
  - As vias 5 e 6 (PWM) e as LED− chaveiam a 1 kHz dentro do mesmo feixe que a via 4 (VBAT_SENSE, alta impedância).
  - O firmware já tira a média de várias leituras. Se o passo 3.4 do roteiro mostrar a BAT oscilando com as fitas acesas, aumente a média ou coloque um capacitor de 100 nF entre J1.4 e J1.7 na IHM.
