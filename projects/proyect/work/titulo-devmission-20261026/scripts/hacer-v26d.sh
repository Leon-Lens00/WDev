#!/bin/bash
# v26d (27/11/2026), sobre v26c: tiles originales de Toys y VP con SetTerrainType al cargar (v26d.py; sólo el j).
# -prueba: prueba_v26d.py registra pedidos y fallos por tile.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26d-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
801b4603d2ece2629817c5520bd5302f3ba42411dbdb0b6453b686f67cab9b81  TerrainDev-Titulo-v26c.w3x
d9e43e287207e51003a4ed8080a9bcf71ea1f8f98145d42df08e96c0cf6d46bb  TerrainDev-Titulo-v26c-intro-original.w3x
d52812e0c10119f29915960cd55e02b0ae7c6471108d6bf07de6519ad4bd8aec  TerrainDev-Titulo-v26c-prueba.w3x
SUMS
(cd puntos/toys156-terreno && sha256sum -c --quiet SHA256SUMS) || { echo "terreno de Toys distinto"; exit 1; }
for Bv in v26c v26c-intro-original v26c-prueba; do
  $W extract TerrainDev-Titulo-$Bv.w3x war3map.w3e -o $P/w.w3e > /dev/null && cmp -s $P/w.w3e v26c/war3map.w3e || { echo "w3e distinto en $Bv"; exit 1; }
done
TER="v26c/war3map.w3e puntos/toys156-terreno/war3map.w3e puntos/vp154-terreno/war3map.w3e"
python3 -I scripts/v26d.py v26c/war3map.j $P/info.j $TER | head -4
for par in "v26c v26d" "v26c-intro-original v26d-intro-original" "v26c-prueba v26d-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  hacer_j() { python3 -I scripts/v26d.py $Bv/war3map.j $P/s.j $TER > /dev/null || return 1
    case $N in *-prueba) python3 -I scripts/prueba_v26d.py $P/s.j $1 > /dev/null ;; *) cp $P/s.j $1 ;; esac; }
  hacer_j $N/war3map.j || exit 1
  hacer_j $P/dos.j && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j'}, difieren
assert d['OnlyInB'] == [] and d['OnlyInA'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), *difieren)
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26d v26d-intro-original v26d-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
