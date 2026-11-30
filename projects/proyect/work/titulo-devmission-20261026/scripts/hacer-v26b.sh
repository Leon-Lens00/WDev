#!/bin/bash
# v26b (27/11/2026), sobre v26a: zona militar invertida. Primero la base de la derecha (escenario 4, no-muertos) y luego
# el campo de la izquierda (5, pingüinos de Yetix, el último), cada uno con su diálogo. Sólo cambia el j: v26b.py
# (+ prueba_v26b.py en la -prueba); diálogo: dialogo_v26b/guion_v26b.py + story.mjs en una copia.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26b-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
515ce51ed10548b678e821db82dc48ce3433b90669475cf9fbd06207eb120ff9  TerrainDev-Titulo-v26a.w3x
f404e80c983b26ab2b1a83a193912435f22a6f4dfa96b7fb0581fb06e2f3f3d9  TerrainDev-Titulo-v26a-intro-original.w3x
7e1bbbd615cb5b518b6652dd83cf1f2520ff6ca4abdbb0e4f4218724e7752783  TerrainDev-Titulo-v26a-prueba.w3x
SUMS
# --- diálogo: guion -> DialogueData con story.mjs en una copia (el original no se toca); igual al guardado ---
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v26b
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v26b.py $DR > /dev/null || exit 1
if [ -f $DLG/v26b.json ]; then
  cmp -s $DR/v26b.json $DLG/v26b.json || { echo "guion distinto del guardado"; exit 1; }
fi
(cd $DR && node tools/story.mjs --input $DR/v26b.json) | tail -1
if [ -f $DLG/DialogueData.j ]; then
  cmp -s $DR/src/DialogueData.j $DLG/DialogueData.j && cmp -s $DR/src/DialogueProjection.j $DLG/DialogueProjection.j || { echo "DialogueData distinto del guardado"; exit 1; }
else
  cp $DR/v26b.json $DR/src/DialogueData.j $DR/src/DialogueProjection.j $DLG/
fi
cmp -s $DLG/DialogueProjection.j scripts/dialogo_v25x/DialogueProjection.j || { echo "proyección distinta de v25x"; exit 1; }
AJ="v26a/puntos-v26a.json scripts/dialogo_v26a/DialogueData.j $DLG/DialogueData.j scripts/dialogo_v25x/DialogueData.j"
BJ="v26a/puntos-v26a.json scripts/dialogo_v26a/DialogueData.j $DR/src/DialogueData.j scripts/dialogo_v25x/DialogueData.j"
for par in "v26a v26b" "v26a-intro-original v26b-intro-original" "v26a-prueba v26b-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  hacer_j() { python3 -I scripts/v26b.py $Bv/war3map.j $P/s.j $1 > /dev/null || return 1
    case $N in *-prueba) python3 -I scripts/prueba_v26b.py $P/s.j $2 > /dev/null ;; *) cp $P/s.j $2 ;; esac; }
  hacer_j "$AJ" $N/war3map.j || exit 1
  hacer_j "$BJ" $P/dos.j && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
for N in v26b v26b-intro-original v26b-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
