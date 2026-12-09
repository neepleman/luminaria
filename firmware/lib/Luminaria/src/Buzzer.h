// Buzzer passivo (tom por PWM). Nao bloqueia: chame atualiza() no loop.
#pragma once
#include <stdint.h>

class Buzzer {
 public:
  void begin();
  void atualiza();
  void bip(uint16_t freq = 2700, uint16_t ms = 60);
  void toca(const uint16_t* notas, uint8_t n);  // pares {freq, ms}; freq 0 = pausa
  void cala();
  bool tocando() const { return n_ > 0; }

  // Sons prontos
  void ok();
  void erro();
  void alerta();

 private:
  void proxima();
  uint16_t fila_[32];
  uint8_t n_ = 0, i_ = 0;
  uint32_t fim_ = 0;
};
