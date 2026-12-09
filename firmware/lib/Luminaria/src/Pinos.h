// Mapa de pinos da placa IHM (rev. com malha de GND). Fonte: hardware/gen/design.py
#pragma once

namespace Pino {
// Entradas analogicas (todas no ADC1: funcionam com WiFi ligado)
constexpr int VBAT = 34;       // bateria / 7,67 (divisor 1M/150k na base, depois da chave)
constexpr int USB_DET = 36;    // saida do carregador USB-C / 11
constexpr int SOLAR_DET = 39;  // saida do carregador solar / 11
constexpr int LDR = 35;        // LDR para +3V3, 10k para GND: mais luz = mais tensao

// Saidas PWM das fitas (driver nao inversor: nivel alto = LED aceso)
constexpr int PWM_QUENTE = 32;
constexpr int PWM_FRIO = 33;

// Encoder KY-040 e botoes
constexpr int ENC_A = 25;      // CLK
constexpr int ENC_B = 26;      // DT
constexpr int ENC_SW = 27;     // botao do encoder (ativo em nivel baixo)
constexpr int BTN_MAX = 13;    // botao interno (ativo em nivel baixo)
constexpr int TOUCH_MAIS = 17; // TTP223 (ativo em nivel alto)
constexpr int TOUCH_MENOS = 16;

// Display IPS 240x240 ST7789 (SPI pela matriz de GPIO, sem CS)
constexpr int TFT_SCK = 23;
constexpr int TFT_MOSI = 22;
constexpr int TFT_RES = 21;
constexpr int TFT_DC = 19;
constexpr int TFT_BLK = 18;

constexpr int BUZZER = 4;      // buzzer passivo via BC547
}  // namespace Pino
