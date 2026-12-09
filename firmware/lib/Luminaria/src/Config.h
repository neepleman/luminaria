// Constantes do hardware. Ajuste aqui (e nao espalhado pelo codigo).
#pragma once
#include <stdint.h>

namespace Config {
// Divisores resistivos (valores nominais; a calibracao fina fica na memoria)
constexpr float DIV_VBAT = (1000.0f + 150.0f) / 150.0f;  // 7,667
constexpr float DIV_CARREGADOR = (100.0f + 10.0f) / 10.0f;  // 11

// Bateria 4S Li-ion
constexpr float VBAT_CHEIA = 16.8f;
constexpr float VBAT_NOMINAL = 14.8f;
constexpr float VBAT_BAIXA = 13.2f;    // aviso
constexpr float VBAT_CRITICA = 12.4f;  // reduzir brilho / desligar antes do BMS

// Carregador presente quando a saida dele passa disto (V, ja multiplicado pelo divisor)
constexpr float CARREGADOR_MIN = 12.0f;

// PWM das fitas: 1 kHz (o IRF3205 tem carga de gate alta; nao subir)
constexpr uint32_t PWM_LED_FREQ = 1000;
constexpr uint8_t PWM_LED_BITS = 10;
constexpr float GAMA = 2.2f;

// Backlight do display
constexpr uint32_t PWM_BLK_FREQ = 5000;
constexpr uint8_t PWM_BLK_BITS = 8;

// Canais LEDC (pares de canais dividem o mesmo timer: 0/1, 2/3, 4/5...)
constexpr uint8_t CH_QUENTE = 0, CH_FRIO = 1;  // timer 0
constexpr uint8_t CH_BUZZER = 2;               // timer 1
constexpr uint8_t CH_BLK = 4;                  // timer 2

// Encoder: transicoes por clique (KY-040 costuma ter 4; confirmar no teste)
constexpr int ENC_PASSOS_POR_CLIQUE = 4;

// Debounce dos botoes (ms)
constexpr uint32_t DEBOUNCE_MS = 30;
}  // namespace Config
