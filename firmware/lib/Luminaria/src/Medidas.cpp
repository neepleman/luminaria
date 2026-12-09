#include "Medidas.h"

#include <Arduino.h>
#include <Preferences.h>

#include "Config.h"
#include "Pinos.h"

static const char* NS = "cal";

void Medidas::begin() {
  analogReadResolution(12);
  for (int p : {Pino::VBAT, Pino::USB_DET, Pino::SOLAR_DET, Pino::LDR}) {
    analogSetPinAttenuation(p, ADC_11db);  // faixa ate ~3,1 V
  }
  Preferences pr;
  pr.begin(NS, true);
  kVbat_ = pr.getFloat("vbat", Config::DIV_VBAT);
  kUsb_ = pr.getFloat("usb", Config::DIV_CARREGADOR);
  kSolar_ = pr.getFloat("solar", Config::DIV_CARREGADOR);
  pr.end();
}

uint32_t Medidas::mediaMv(int pino, uint8_t n) {
  uint32_t s = 0;
  for (uint8_t i = 0; i < n; i++) s += analogReadMilliVolts(pino);  // usa a calibracao de fabrica do ADC
  return s / n;
}

Leitura Medidas::le(uint8_t n) {
  Leitura l;
  l.mvVbat = mediaMv(Pino::VBAT, n);
  l.mvUsb = mediaMv(Pino::USB_DET, n);
  l.mvSolar = mediaMv(Pino::SOLAR_DET, n);
  l.mvLdr = mediaMv(Pino::LDR, n);
  l.vbat = l.mvVbat * kVbat_ / 1000.0f;
  l.usb = l.mvUsb * kUsb_ / 1000.0f;
  l.solar = l.mvSolar * kSolar_ / 1000.0f;
  l.ldr = l.mvLdr / 33.0f;  // 3300 mV = 100 %
  return l;
}

bool Medidas::usbConectado(const Leitura& l) const { return l.usb > Config::CARREGADOR_MIN; }
bool Medidas::solarConectado(const Leitura& l) const { return l.solar > Config::CARREGADOR_MIN; }

float Medidas::percentual(float v) {
  // Curva aproximada de Li-ion por celula (repouso)
  static const float tab[][2] = {{3.00f, 0}, {3.45f, 5}, {3.60f, 15}, {3.70f, 35}, {3.80f, 55},
                                 {3.90f, 70}, {4.00f, 82}, {4.10f, 93}, {4.20f, 100}};
  const float c = v / 4.0f;
  if (c <= tab[0][0]) return 0;
  for (size_t i = 1; i < sizeof(tab) / sizeof(tab[0]); i++) {
    if (c <= tab[i][0]) {
      const float t = (c - tab[i - 1][0]) / (tab[i][0] - tab[i - 1][0]);
      return tab[i - 1][1] + t * (tab[i][1] - tab[i - 1][1]);
    }
  }
  return 100;
}

void Medidas::calibraVbat(float v) {
  const uint32_t mv = mediaMv(Pino::VBAT, 64);
  if (mv > 100) kVbat_ = v * 1000.0f / mv;
  salva();
}
void Medidas::calibraUsb(float v) {
  const uint32_t mv = mediaMv(Pino::USB_DET, 64);
  if (mv > 100) kUsb_ = v * 1000.0f / mv;
  salva();
}
void Medidas::calibraSolar(float v) {
  const uint32_t mv = mediaMv(Pino::SOLAR_DET, 64);
  if (mv > 100) kSolar_ = v * 1000.0f / mv;
  salva();
}
void Medidas::zeraCalibracao() {
  kVbat_ = Config::DIV_VBAT;
  kUsb_ = kSolar_ = Config::DIV_CARREGADOR;
  salva();
}
void Medidas::salva() {
  Preferences pr;
  pr.begin(NS, false);
  pr.putFloat("vbat", kVbat_);
  pr.putFloat("usb", kUsb_);
  pr.putFloat("solar", kSolar_);
  pr.end();
}
