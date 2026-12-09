// Fitas de LED quente e fria (PWM no gate dos IRF3205).
#pragma once
#include <stdint.h>

class Leds {
 public:
  void begin();
  // brilho 0..100 %, mistura 0 (so quente) .. 100 (so frio). Com correcao de gama.
  void define(float brilho, float mistura);
  // Controle direto de cada canal, 0..100 % (com gama). Usado nos testes.
  void canais(float quente, float frio);
  // Duty cru 0..1023, sem gama (para medir com o multimetro).
  void cru(uint32_t quente, uint32_t frio);
  void apaga() { cru(0, 0); }
  uint32_t dutyQuente() const { return dq_; }
  uint32_t dutyFrio() const { return df_; }

 private:
  static uint32_t gama(float pct);
  uint32_t dq_ = 0, df_ = 0;
};
