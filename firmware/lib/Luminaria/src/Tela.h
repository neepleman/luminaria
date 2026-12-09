// Display IPS 240x240 ST7789 (sem CS) e backlight por PWM.
#pragma once
#include <Adafruit_ST7789.h>

#include "Pinos.h"

class Tela {
 public:
  void begin();
  void brilho(uint8_t pct);  // 0 = backlight apagado
  uint8_t brilho() const { return brilho_; }
  Adafruit_ST7789& gfx() { return tft_; }
  void testeCores();  // tela de teste: faixas de cor, borda e texto

 private:
  Adafruit_ST7789 tft_{&SPI, -1, Pino::TFT_DC, Pino::TFT_RES};
  uint8_t brilho_ = 0;
};
