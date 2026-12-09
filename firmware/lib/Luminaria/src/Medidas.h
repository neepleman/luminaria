// Leituras analogicas: bateria, carregadores e LDR. Calibracao guardada na memoria (NVS).
#pragma once
#include <stdint.h>

struct Leitura {
  float vbat;       // V na bateria (depois da chave geral)
  float usb;        // V na saida do carregador USB-C
  float solar;      // V na saida do carregador solar
  float ldr;        // 0..100 % (mais luz = maior)
  uint32_t mvVbat, mvUsb, mvSolar, mvLdr;  // mV no pino do ESP32
};

class Medidas {
 public:
  void begin();
  Leitura le(uint8_t amostras = 32);
  bool usbConectado(const Leitura& l) const;
  bool solarConectado(const Leitura& l) const;
  // Bateria 0..100 % aproximada pela tensao (sem carga nas fitas fica mais exato)
  static float percentual(float vbat);

  // Calibracao: informe a tensao medida com o multimetro e o fator e recalculado.
  void calibraVbat(float vReal);
  void calibraUsb(float vReal);
  void calibraSolar(float vReal);
  void zeraCalibracao();
  float fatorVbat() const { return kVbat_; }
  float fatorUsb() const { return kUsb_; }
  float fatorSolar() const { return kSolar_; }

 private:
  static uint32_t mediaMv(int pino, uint8_t n);
  void salva();
  float kVbat_, kUsb_, kSolar_;
};
