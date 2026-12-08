#!/usr/bin/env bash
# Exporta Gerber (para o FlatCAM), furacao Excellon, STEP 3D e PDF de montagem.
# Uso: ./exporta.sh [base|ihm]
set -euo pipefail
cd "$(dirname "$0")/.."
export KICAD7_3DMODEL_DIR="$PWD/lib/3d" KICAD6_3DMODEL_DIR="$PWD/lib/3d"
for nome in "${@:-base ihm}"; do
  for n in $nome; do
    pcb="$n/$n.kicad_pcb"
    out="$n/fabricacao"
    python3 gen/modelos3d.py "$pcb"
    rm -rf "$out"; mkdir -p "$out"
    # Cobre de baixo (fresar), contorno, serigrafia e o mapa dos jumpers (F.Cu = fios por cima)
    kicad-cli pcb export gerbers --layers B.Cu,Edge.Cuts,F.SilkS,F.Cu --no-x2 --no-netlist \
      -o "$out/" "$pcb" >/dev/null
    # Furos: Excellon em mm, formato decimal (o FlatCAM le direto)
    kicad-cli pcb export drill --format excellon --excellon-units mm \
      --excellon-zeros-format decimal --generate-map --map-format pdf -o "$out/" "$pcb" >/dev/null
    # 3D
    kicad-cli pcb export step --force -o "$n/$n.step" "$pcb" >/dev/null 2>&1 || true
    # PDF de montagem (vista de cima: serigrafia + contorno) e do cobre (vista de baixo)
    kicad-cli pcb export pdf --black-and-white --layers F.SilkS,F.Cu,Edge.Cuts -o "$n/$n-montagem.pdf" "$pcb" >/dev/null
    kicad-cli pcb export pdf --black-and-white --layers B.Cu,Edge.Cuts --mirror -o "$n/$n-cobre-vista-de-baixo.pdf" "$pcb" >/dev/null
    echo "$n: $(ls "$out" | tr '\n' ' ')"
  done
done
