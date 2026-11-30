#!/bin/bash
# v25x (27/11/2026), sobre v25w: sin Refuerzo tras el último jefe, refuerzos lanzados que chocan (hasta 1500) y
# diálogos con la infección Evo más el epílogo (v25x.py; guion dialogo_v25x/guion_v25x.py + story.mjs en una copia).
# Sólo cambia war3map.j.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v25x-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
950cbda3c71fdfa542eb7edff12f66a75e6534750642d666df508b77e2f6bee5  TerrainDev-Titulo-v25w.w3x
c29f3609ca4c49fc763113740c2b161e2765f1e2de308f59ba1248d19c5829f9  TerrainDev-Titulo-v25w-intro-original.w3x
1498e1eff1618a85078a0ab6c467eac1abba4227a982e8811c91c41a3e9d476d  TerrainDev-Titulo-v25w-prueba.w3x
SUMS
# --- diálogo: guion -> DialogueData con story.mjs en una copia (el original no se toca); igual al guardado ---
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v25x
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v25x.py $DR > /dev/null || exit 1
if [ -f $DLG/v25x.json ]; then
  cmp -s $DR/v25x.json $DLG/v25x.json || { echo "guion distinto del guardado"; exit 1; }
fi
(cd $DR && node tools/story.mjs --input $DR/v25x.json) | tail -1
if [ -f $DLG/DialogueData.j ]; then
  cmp -s $DR/src/DialogueData.j $DLG/DialogueData.j && cmp -s $DR/src/DialogueProjection.j $DLG/DialogueProjection.j || { echo "DialogueData distinto del guardado"; exit 1; }
else
  cp $DR/v25x.json $DR/src/DialogueData.j $DR/src/DialogueProjection.j $DLG/
fi
A25X="$DLG/DialogueData.j $DLG/DialogueProjection.j scripts/dialogo_v25s/DialogueData.j"
for par in "v25w v25x" "v25w-intro-original v25x-intro-original" "v25w-prueba v25x-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v25x.py $Bv/war3map.j $N/war3map.j $A25X > /dev/null || exit 1
  python3 -I scripts/v25x.py $Bv/war3map.j $P/dos.j $A25X > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert d['OnlyInA'] == [] and d['OnlyInB'] == [], d
print('difieren', *difieren)
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v25x v25x-intro-original v25x-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
