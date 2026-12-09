// PWM (LEDC) compativel com o core Arduino-ESP32 2.x e 3.x.
#pragma once
#include <Arduino.h>

namespace Pwm {
inline void escreve(int pino, uint8_t canal, uint32_t duty) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(pino, duty);
#else
  (void)pino;
  ledcWrite(canal, duty);
#endif
}

inline void inicia(int pino, uint8_t canal, uint32_t freq, uint8_t bits) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttachChannel(pino, freq, bits, canal);
#else
  ledcSetup(canal, freq, bits);
  ledcAttachPin(pino, canal);
#endif
  escreve(pino, canal, 0);
}

inline void tom(int pino, uint8_t canal, uint32_t freq) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWriteTone(pino, freq);
#else
  (void)pino;
  ledcWriteTone(canal, freq);
#endif
}
}  // namespace Pwm
