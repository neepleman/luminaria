#include "Buzzer.h"

#include <Arduino.h>

#include "Config.h"
#include "Pinos.h"
#include "Pwm.h"

void Buzzer::begin() {
  Pwm::inicia(Pino::BUZZER, Config::CH_BUZZER, 2000, 10);
  cala();
}

void Buzzer::cala() {
  Pwm::tom(Pino::BUZZER, Config::CH_BUZZER, 0);
  n_ = i_ = 0;
}

void Buzzer::toca(const uint16_t* notas, uint8_t n) {
  if (n > sizeof(fila_) / sizeof(fila_[0]) / 2) n = sizeof(fila_) / sizeof(fila_[0]) / 2;
  for (uint8_t k = 0; k < 2 * n; k++) fila_[k] = notas[k];
  n_ = n;
  i_ = 0;
  proxima();
}

void Buzzer::proxima() {
  if (i_ >= n_) {
    cala();
    return;
  }
  Pwm::tom(Pino::BUZZER, Config::CH_BUZZER, fila_[2 * i_]);
  fim_ = millis() + fila_[2 * i_ + 1];
  i_++;
}

void Buzzer::atualiza() {
  if (n_ && (int32_t)(millis() - fim_) >= 0) proxima();
}

void Buzzer::bip(uint16_t f, uint16_t ms) {
  const uint16_t s[] = {f, ms};
  toca(s, 1);
}
void Buzzer::ok() {
  static const uint16_t s[] = {2000, 70, 0, 40, 3000, 90};
  toca(s, 3);
}
void Buzzer::erro() {
  static const uint16_t s[] = {600, 150, 0, 60, 400, 250};
  toca(s, 3);
}
void Buzzer::alerta() {
  static const uint16_t s[] = {3000, 120, 0, 120, 3000, 120, 0, 120, 3000, 120};
  toca(s, 5);
}
