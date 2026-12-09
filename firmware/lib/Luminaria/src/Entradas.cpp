#include "Entradas.h"

#include <Arduino.h>

#include "Config.h"
#include "Pinos.h"

static volatile int32_t passos = 0;
static volatile uint8_t estadoAB = 0;

// Tabela de quadratura: (estado anterior << 2 | estado novo) -> -1, 0, +1
static const int8_t QUAD[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};

static void IRAM_ATTR isrEncoder() {
  const uint8_t ab = (digitalRead(Pino::ENC_A) << 1) | digitalRead(Pino::ENC_B);
  passos += QUAD[(estadoAB << 2) | ab];
  estadoAB = ab;
}

static const int PINO[] = {Pino::ENC_SW, Pino::BTN_MAX, Pino::TOUCH_MAIS, Pino::TOUCH_MENOS};
static const bool ATIVO_ALTO[] = {false, false, true, true};

void Entradas::begin() {
  // KY-040: CLK/DT ja tem pull-up no modulo; o SW nem sempre
  pinMode(Pino::ENC_A, INPUT);
  pinMode(Pino::ENC_B, INPUT);
  pinMode(Pino::ENC_SW, INPUT_PULLUP);
  pinMode(Pino::BTN_MAX, INPUT_PULLUP);
  pinMode(Pino::TOUCH_MAIS, INPUT);  // TTP223 tem saida push-pull
  pinMode(Pino::TOUCH_MENOS, INPUT);
  estadoAB = (digitalRead(Pino::ENC_A) << 1) | digitalRead(Pino::ENC_B);
  attachInterrupt(digitalPinToInterrupt(Pino::ENC_A), isrEncoder, CHANGE);
  attachInterrupt(digitalPinToInterrupt(Pino::ENC_B), isrEncoder, CHANGE);
  for (int i = 0; i < (int)Botao::N; i++) estavel_[i] = ultimo_[i] = nivelCru((Botao)i);
}

bool Entradas::nivelCru(Botao b) const {
  const int i = (int)b;
  return digitalRead(PINO[i]) == (ATIVO_ALTO[i] ? HIGH : LOW);
}

void Entradas::atualiza() {
  const uint32_t agora = millis();
  for (int i = 0; i < (int)Botao::N; i++) {
    const bool v = nivelCru((Botao)i);
    if (v != ultimo_[i]) {
      ultimo_[i] = v;
      mudou_[i] = agora;
    }
    if (v != estavel_[i] && agora - mudou_[i] >= Config::DEBOUNCE_MS) {
      estavel_[i] = v;
      if (v) {
        desde_[i] = agora;
        longoAvisado_[i] = false;
      } else if (!longoAvisado_[i]) {
        clique_[i] = true;
      }
    }
  }
}

int Entradas::giro() {
  noInterrupts();
  const int32_t p = passos;
  interrupts();
  const int cliques = (p - lidos_) / Config::ENC_PASSOS_POR_CLIQUE;
  lidos_ += cliques * Config::ENC_PASSOS_POR_CLIQUE;
  return cliques;
}

int32_t Entradas::passosCrus() const {
  noInterrupts();
  const int32_t p = passos;
  interrupts();
  return p;
}

void Entradas::zeraPassos() {
  noInterrupts();
  passos = 0;
  interrupts();
  lidos_ = 0;
}

bool Entradas::clicou(Botao b) {
  const int i = (int)b;
  const bool c = clique_[i];
  clique_[i] = false;
  return c;
}

bool Entradas::segurou(Botao b, uint32_t ms) {
  const int i = (int)b;
  if (estavel_[i] && !longoAvisado_[i] && millis() - desde_[i] >= ms) {
    longoAvisado_[i] = true;
    return true;
  }
  return false;
}
