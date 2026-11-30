#!/bin/bash
# v26k (27/11/2026), sobre v26j: la Costa del Caribe tras VP (orden 0 1 2 3 6 4 5) y diálogos ajustados a ese orden.
# Sólo cambia el j: v26k.py (también en la -prueba, registro lat/v26k-1.txt); diálogo: dialogo_v26k/guion_v26k.py +
# story.mjs en una copia del dialogue-system (el original no se toca).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26k-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
d6c0a1b7ae73370e35153644b315d125db955714c7f9d9b840293bc21ca735d4  TerrainDev-Titulo-v26j.w3x
721235eff71b97ecc9843bd9c33dc43f5eb3009104ac769401a47299e6e1df6a  TerrainDev-Titulo-v26j-intro-original.w3x
a030e8b53ba00477bd6695ba2ca496a6d9cee8f9a58aaca13b5c58894f13d7f9  TerrainDev-Titulo-v26j-prueba.w3x
SUMS
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v26k
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v26k.py $DR > /dev/null || exit 1
cmp -s $DR/v26k.json $DLG/v26k.json || { echo "guion distinto del guardado"; exit 1; }
(cd $DR && node tools/story.mjs --input $DR/v26k.json) | tail -1
cmp -s $DR/src/DialogueData.j $DLG/DialogueData.j && cmp -s $DR/src/DialogueProjection.j $DLG/DialogueProjection.j || { echo "DialogueData distinto del guardado"; exit 1; }
cmp -s $DLG/DialogueProjection.j scripts/dialogo_v25x/DialogueProjection.j || { echo "proyección distinta de v25x"; exit 1; }
DJ="scripts/dialogo_v26g/DialogueData.j $DLG/DialogueData.j scripts/dialogo_v25x/DialogueData.j"
for par in "v26j v26k" "v26j-intro-original v26k-intro-original" "v26j-prueba v26k-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v26k.py $Bv/war3map.j $N/war3map.j $DJ > /dev/null || exit 1
  python3 -I scripts/v26k.py $Bv/war3map.j $P/dos.j $DJ > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
print('difieren', *difieren)
PYEOF
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26k v26k-intro-original v26k-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
