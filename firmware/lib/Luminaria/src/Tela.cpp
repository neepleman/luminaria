#include "Tela.h"

#include <SPI.h>

#include "Config.h"
#include "Pinos.h"
#include "Pwm.h"

void Tela::begin() {
  Pwm::inicia(Pino::TFT_BLK, Config::CH_BLK, Config::PWM_BLK_FREQ, Config::PWM_BLK_BITS);
  brilho(0);
  SPI.begin(Pino::TFT_SCK, -1, Pino::TFT_MOSI, -1);
  // Modulos 240x240 sem pino CS precisam de SPI modo 3 (se ficar preto, teste SPI_MODE2)
  tft_.init(240, 240, SPI_MODE3);
  tft_.setSPISpeed(40000000);
  tft_.setRotation(2);
  tft_.fillScreen(ST77XX_BLACK);
  brilho(100);
}

void Tela::brilho(uint8_t pct) {
  if (pct > 100) pct = 100;
  brilho_ = pct;
  Pwm::escreve(Pino::TFT_BLK, Config::CH_BLK, (uint32_t)pct * 255 / 100);
}

void Tela::testeCores() {
  const uint16_t cores[] = {ST77XX_RED, ST77XX_GREEN, ST77XX_BLUE, ST77XX_WHITE, ST77XX_BLACK};
  for (int i = 0; i < 5; i++) tft_.fillRect(0, i * 48, 240, 48, cores[i]);
  tft_.drawRect(0, 0, 240, 240, ST77XX_YELLOW);
  tft_.setTextColor(ST77XX_YELLOW);
  tft_.setTextSize(3);
  tft_.setCursor(30, 200);
  tft_.print("LUMINARIA");
}
