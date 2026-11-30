#!/bin/bash
# v26g (27/11/2026), sobre v26f: diálogo de la Costa del Caribe (segundo juego, páginas 42-55) y comando -calibrar.
# Sólo cambia el j: v26g.py (+ prueba_v26g.py en la -prueba); diálogo: dialogo_v26g/guion_v26g.py + story.mjs en una copia.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26g-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
705aec5ffab3e65f00ead1af95b440164d3170ecba923175abdcdf80cc6f2be0  TerrainDev-Titulo-v26f.w3x
5173269454caa98981648ad7f118681eaa226908ee645f46e235dd6710131562  TerrainDev-Titulo-v26f-intro-original.w3x
98aab7c991169dffc1fa1fb749f404d09d5cd7d44284e0e32700a7fdc5eb951e  TerrainDev-Titulo-v26f-prueba.w3x
SUMS
# --- diálogo: guion -> DialogueData con story.mjs en una copia (el original no se toca); igual al guardado ---
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v26g
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v26g.py $DR > /dev/null || exit 1
cmp -s $DR/v26g.json $DLG/v26g.json || { echo "guion distinto del guardado"; exit 1; }
(cd $DR && node tools/story.mjs --input $DR/v26g.json) | tail -1
cmp -s $DR/src/DialogueData.j $DLG/DialogueData.j && cmp -s $DR/src/DialogueProjection.j $DLG/DialogueProjection.j || { echo "DialogueData distinto del guardado"; exit 1; }
cmp -s $DLG/DialogueProjection.j scripts/dialogo_v25x/DialogueProjection.j || { echo "proyección distinta de v25x"; exit 1; }
AJ="scripts/dialogo_v26b/DialogueData.j $DLG/DialogueData.j scripts/dialogo_v25x/DialogueData.j"
BJ="scripts/dialogo_v26b/DialogueData.j $DR/src/DialogueData.j scripts/dialogo_v25x/DialogueData.j"
for par in "v26f v26g" "v26f-intro-original v26g-intro-original" "v26f-prueba v26g-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  hacer_j() { python3 -I scripts/v26g.py $Bv/war3map.j $P/s.j $1 > /dev/null || return 1
    case $N in *-prueba) python3 -I scripts/prueba_v26g.py $P/s.j $2 > /dev/null ;; *) cp $P/s.j $2 ;; esac; }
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
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26g v26g-intro-original v26g-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
