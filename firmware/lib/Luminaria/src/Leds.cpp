#include "Leds.h"

#include <math.h>

#include "Config.h"
#include "Pinos.h"
#include "Pwm.h"

void Leds::begin() {
  Pwm::inicia(Pino::PWM_QUENTE, Config::CH_QUENTE, Config::PWM_LED_FREQ, Config::PWM_LED_BITS);
  Pwm::inicia(Pino::PWM_FRIO, Config::CH_FRIO, Config::PWM_LED_FREQ, Config::PWM_LED_BITS);
  apaga();
}

uint32_t Leds::gama(float pct) {
  if (pct <= 0) return 0;
  if (pct >= 100) return (1u << Config::PWM_LED_BITS) - 1;
  const float max = (1u << Config::PWM_LED_BITS) - 1;
  return (uint32_t)lroundf(powf(pct / 100.0f, Config::GAMA) * max);
}

void Leds::cru(uint32_t quente, uint32_t frio) {
  const uint32_t max = (1u << Config::PWM_LED_BITS) - 1;
  dq_ = quente > max ? max : quente;
  df_ = frio > max ? max : frio;
  Pwm::escreve(Pino::PWM_QUENTE, Config::CH_QUENTE, dq_);
  Pwm::escreve(Pino::PWM_FRIO, Config::CH_FRIO, df_);
}

void Leds::canais(float quente, float frio) { cru(gama(quente), gama(frio)); }

void Leds::define(float brilho, float mistura) {
  if (mistura < 0) mistura = 0;
  if (mistura > 100) mistura = 100;
  // No meio (50%) os dois canais ficam no brilho pedido; nas pontas, so um deles.
  const float m = mistura / 100.0f;
  const float kq = m <= 0.5f ? 1.0f : (1.0f - m) * 2.0f;
  const float kf = m >= 0.5f ? 1.0f : m * 2.0f;
  canais(brilho * kq, brilho * kf);
}
