// Firmware de BANCADA da Luminaria: testa cada parte do hardware pela serial (115200).
// Usa os mesmos modulos (lib/Luminaria) que o firmware final vai usar.
// Digite "?" no monitor serial para ver os comandos.
#include <Luminaria.h>

Leds leds;
Medidas medidas;
Entradas entradas;
Buzzer buzzer;
Tela tela;

static const char* AJUDA = R"(
=== LUMINARIA - BANCADA ===
 ?            este menu
 info         versao, calibracao, motivo do ultimo reset
 -- IHM (funciona so com o USB) --
 bz           buzzer: bip, ok, erro, alerta e varredura de frequencia
 tela         tela de teste (cores) e rampa do backlight
 tb N         backlight em N %
 ent          entradas ao vivo: encoder, botao do encoder, MAX, touch + e -
 med          leituras analogicas ao vivo (bateria, USB, solar, LDR)
 -- Fitas (precisa da base ligada) --
 q N          canal QUENTE em N % (com gama)
 f N          canal FRIO em N % (com gama)
 l B M        brilho B % e mistura M (0 = quente, 100 = frio)
 cru N        duty cru N/1023 nos dois canais (para medir com o multimetro)
 rampa        sobe e desce cada canal e depois a mistura
 0            apaga as fitas
 stress M     as duas fitas em 100 % por M minutos, mostrando a bateria
 -- Calibracao (fica gravada) --
 cv V         informa a tensao REAL da bateria (multimetro) e calibra
 cu V         idem, saida do carregador USB-C
 cs V         idem, saida do carregador solar
 cz           volta a calibracao para os valores nominais
 Qualquer tecla para os modos "ao vivo".
)";

static bool parar() {
  if (Serial.available()) {
    while (Serial.available()) Serial.read();
    return true;
  }
  return false;
}

static void espera(uint32_t ms) {
  const uint32_t t = millis();
  while (millis() - t < ms) {
    buzzer.atualiza();
    entradas.atualiza();
    delay(2);
  }
}

static void info() {
  Serial.printf("Luminaria bancada | core %d.%d.%d | chip rev %d | %u MHz\n", ESP_ARDUINO_VERSION_MAJOR,
                ESP_ARDUINO_VERSION_MINOR, ESP_ARDUINO_VERSION_PATCH, (int)ESP.getChipRevision(),
                (unsigned)ESP.getCpuFreqMHz());
  Serial.printf("Reset: %d | Fatores: vbat %.4f  usb %.4f  solar %.4f\n", (int)esp_reset_reason(),
                medidas.fatorVbat(), medidas.fatorUsb(), medidas.fatorSolar());
}

static void testeBuzzer() {
  Serial.println("Bip 2,7 kHz, ok, erro, alerta e varredura 500 a 5000 Hz.");
  buzzer.bip();
  espera(500);
  buzzer.ok();
  espera(700);
  buzzer.erro();
  espera(800);
  buzzer.alerta();
  espera(1300);
  for (uint16_t f = 500; f <= 5000; f += 100) {
    buzzer.bip(f, 40);
    espera(40);
  }
  buzzer.cala();
  Serial.println("O som mais alto costuma ficar perto de 2,7 kHz. Fim.");
}

static void testeTela() {
  Serial.println("Faixas: vermelho, verde, azul, branco, preto; borda amarela; texto LUMINARIA.");
  tela.testeCores();
  for (int b = 100; b >= 0; b -= 5) {
    tela.brilho(b);
    espera(60);
  }
  for (int b = 0; b <= 100; b += 5) {
    tela.brilho(b);
    espera(60);
  }
  Serial.println("Backlight apagou e voltou devagar? Cores na ordem certa? (se R e B trocados, avise)");
}

static void aoVivoEntradas() {
  Serial.println("Gire o encoder e aperte os botoes. Qualquer tecla para sair.");
  entradas.zeraPassos();
  int cliques = 0;
  uint32_t t = 0;
  while (!parar()) {
    entradas.atualiza();
    buzzer.atualiza();
    const int g = entradas.giro();
    if (g) {
      cliques += g;
      buzzer.bip(g > 0 ? 3000 : 2200, 15);
    }
    for (int i = 0; i < (int)Botao::N; i++) {
      if (entradas.clicou((Botao)i)) buzzer.bip(1800, 40);
      if (entradas.segurou((Botao)i)) buzzer.bip(1200, 150);
    }
    if (millis() - t > 200) {
      t = millis();
      Serial.printf("passos %5ld  cliques %4d | ENC_SW %d  MAX %d  TOUCH+ %d  TOUCH- %d\n",
                    (long)entradas.passosCrus(), cliques, entradas.pressionado(Botao::ENCODER),
                    entradas.pressionado(Botao::MAX), entradas.pressionado(Botao::MAIS),
                    entradas.pressionado(Botao::MENOS));
    }
    delay(2);
  }
}

static void aoVivoMedidas() {
  Serial.println("Leituras a cada 0,5 s. Qualquer tecla para sair.");
  while (!parar()) {
    const Leitura l = medidas.le();
    Serial.printf("BAT %6.2f V (%4lu mV, %3.0f%%) | USB %5.2f V (%4lu mV)%s | SOLAR %5.2f V (%4lu mV)%s | LDR %3.0f%% (%4lu mV)\n",
                  l.vbat, (unsigned long)l.mvVbat, Medidas::percentual(l.vbat), l.usb,
                  (unsigned long)l.mvUsb, medidas.usbConectado(l) ? " LIGADO" : "", l.solar,
                  (unsigned long)l.mvSolar, medidas.solarConectado(l) ? " LIGADO" : "", l.ldr,
                  (unsigned long)l.mvLdr);
    espera(500);
  }
}

static void rampa() {
  Serial.println("Quente sobe/desce, frio sobe/desce, depois a mistura de quente para frio a 60 %.");
  for (int c = 0; c < 2; c++) {
    for (int p = 0; p <= 100; p++) {
      c ? leds.canais(0, p) : leds.canais(p, 0);
      espera(25);
    }
    for (int p = 100; p >= 0; p--) {
      c ? leds.canais(0, p) : leds.canais(p, 0);
      espera(25);
    }
  }
  for (int m = 0; m <= 100; m++) {
    leds.define(60, m);
    espera(40);
  }
  leds.apaga();
  Serial.println("Fim. O brilho deve subir de forma uniforme, sem saltos nem piscar.");
}

static void stress(int minutos) {
  Serial.printf("Duas fitas a 100 %% por %d min. Toque nos IRF3205 e no XL4016. Tecla para parar.\n", minutos);
  leds.canais(100, 100);
  const uint32_t t0 = millis();
  while (millis() - t0 < (uint32_t)minutos * 60000UL) {
    const Leitura l = medidas.le();
    Serial.printf("%3lu s  BAT %.2f V\n", (unsigned long)((millis() - t0) / 1000), l.vbat);
    if (l.vbat > 3 && l.vbat < Config::VBAT_CRITICA) {
      Serial.println("Bateria critica: parando.");
      break;
    }
    for (int i = 0; i < 100; i++) {
      if (parar()) {
        leds.apaga();
        Serial.println("Parado.");
        return;
      }
      espera(100);
    }
  }
  leds.apaga();
  Serial.println("Fim do stress.");
}

static void executa(String linha) {
  linha.trim();
  if (!linha.length()) return;
  const int esp = linha.indexOf(' ');
  const String cmd = esp < 0 ? linha : linha.substring(0, esp);
  const String arg = esp < 0 ? "" : linha.substring(esp + 1);
  const float a = arg.toFloat();
  const float b = arg.indexOf(' ') < 0 ? 0 : arg.substring(arg.indexOf(' ') + 1).toFloat();

  if (cmd == "?") Serial.print(AJUDA);
  else if (cmd == "info") info();
  else if (cmd == "bz") testeBuzzer();
  else if (cmd == "tela") testeTela();
  else if (cmd == "tb") tela.brilho(a);
  else if (cmd == "ent") aoVivoEntradas();
  else if (cmd == "med") aoVivoMedidas();
  else if (cmd == "q") leds.canais(a, 0);
  else if (cmd == "f") leds.canais(0, a);
  else if (cmd == "l") leds.define(a, b);
  else if (cmd == "cru") leds.cru(a, a);
  else if (cmd == "rampa") rampa();
  else if (cmd == "0") leds.apaga();
  else if (cmd == "stress") stress(a > 0 ? (int)a : 10);
  else if (cmd == "cv") medidas.calibraVbat(a);
  else if (cmd == "cu") medidas.calibraUsb(a);
  else if (cmd == "cs") medidas.calibraSolar(a);
  else if (cmd == "cz") medidas.zeraCalibracao();
  else {
    Serial.println("Comando desconhecido. Digite ?");
    buzzer.erro();
    return;
  }
  if (cmd == "q" || cmd == "f" || cmd == "l" || cmd == "cru" || cmd == "0")
    Serial.printf("duty quente %lu  frio %lu  (de 1023)\n", (unsigned long)leds.dutyQuente(),
                  (unsigned long)leds.dutyFrio());
  if (cmd[0] == 'c' && cmd.length() == 2) info();
}

void setup() {
  leds.begin();  // primeiro: garante as fitas apagadas
  Serial.begin(115200);
  medidas.begin();
  entradas.begin();
  buzzer.begin();
  tela.begin();
  tela.gfx().setTextSize(3);
  tela.gfx().setTextColor(ST77XX_WHITE, ST77XX_BLACK);
  tela.gfx().setCursor(30, 20);
  tela.gfx().print("BANCADA");
  delay(300);
  info();
  Serial.print(AJUDA);
  buzzer.ok();
}

void loop() {
  static String linha;
  static uint32_t t = 0;
  buzzer.atualiza();
  entradas.atualiza();
  while (Serial.available()) {
    const char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (linha.length()) {
        Serial.printf("> %s\n", linha.c_str());
        executa(linha);
      }
      linha = "";
    } else {
      linha += c;
    }
  }
  if (millis() - t > 1000) {  // na tela: bateria e carregadores
    t = millis();
    const Leitura l = medidas.le(16);
    auto& g = tela.gfx();
    g.setTextSize(2);
    g.setCursor(20, 90);
    g.printf("BAT %5.2f V  ", l.vbat);
    g.setCursor(20, 120);
    g.printf("USB %s  SOL %s ", medidas.usbConectado(l) ? "SIM" : "nao", medidas.solarConectado(l) ? "SIM" : "nao");
    g.setCursor(20, 150);
    g.printf("LDR %3.0f %%  ", l.ldr);
  }
}
