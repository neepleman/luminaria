// Encoder KY-040, botao do encoder, botao MAX interno e os dois touch TTP223.
#pragma once
#include <stdint.h>

enum class Botao : uint8_t { ENCODER = 0, MAX, MAIS, MENOS, N };

class Entradas {
 public:
  void begin();
  void atualiza();  // chamar no loop (debounce e eventos)

  int giro();                  // cliques do encoder desde a ultima chamada (+ horario)
  int32_t passosCrus() const;  // transicoes brutas (para o teste de bancada)
  void zeraPassos();

  bool pressionado(Botao b) const { return estavel_[(int)b]; }
  bool clicou(Botao b);  // soltou antes do tempo de "segurar" (consome o evento)
  bool segurou(Botao b, uint32_t ms = 800);  // segurou por ms (uma vez por toque)
  bool nivelCru(Botao b) const;  // leitura direta do pino, ja na logica "ativo = true"

 private:
  bool estavel_[(int)Botao::N] = {};
  bool ultimo_[(int)Botao::N] = {};
  uint32_t mudou_[(int)Botao::N] = {};
  uint32_t desde_[(int)Botao::N] = {};
  bool clique_[(int)Botao::N] = {};
  bool longo_[(int)Botao::N] = {};
  bool longoAvisado_[(int)Botao::N] = {};
  int32_t lidos_ = 0;
};
