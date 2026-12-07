#!/bin/bash
# v33m (07/12/2026), sobre v33l: historia del viaje de 13. Llegada por posición de viaje (3 juegos de 70/70/56 páginas
# regenerados con story.mjs del dialogue-system en una copia y comparados con los guardados en dialogo_v33m) y 92 charlas
# (al aparecer y al morir los jefes de cada wave). j: scripts/v33m.py. Cambian j y wts.
# Variantes: v33m, v33m-lan, v33m-mapa2 y v33m-tienda. Uso: hacer-v33m.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33m-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
377f3591a8f0fd42b5d2a6628ee45d2844c06243c360b7e40ed1c95bc73c149d  TerrainDev-Titulo-v33l.w3x
098c4feb91587caf6bf21a1def199985577c2d055a06551676380815ad471025  TerrainDev-Titulo-v33l-lan.w3x
57e9163cacf9c2d2674800afc66b24b355b3e08da21b53e76ced077bccfa3aae  TerrainDev-Titulo-v33l-mapa2.w3x
e0d5d4ce9cb4db2559461e467783d269468b135c8b2361d2b54b49790706f297  TerrainDev-Titulo-v33l-tienda.w3x
SUMS
base() { echo ${1/v33m/v33l}; }
VS="v33m v33m-lan v33m-mapa2 v33m-tienda"
for V in v33l v33l-lan v33l-mapa2 v33l-tienda; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
# Guiones: story.mjs en una copia (el dialogue-system original no se toca).
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v33m
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v33m.py $DR || exit 1
for f in v33m-paginas.json v33m-charlas.json; do cmp -s $DR/$f $DLG/$f || { echo "$f distinto del guardado"; exit 1; }; done
for k in 1 2 3; do
  cmp -s $DR/v33m-$k.json $DLG/v33m-$k.json || { echo "guion $k distinto del guardado"; exit 1; }
  (cd $DR && node tools/story.mjs --input $DR/v33m-$k.json) | tail -1
  cmp -s $DR/src/DialogueData.j $DLG/DialogueData-$k.j || { echo "DialogueData $k distinto del guardado"; exit 1; }
  cmp -s $DR/src/DialogueProjection.j scripts/dialogo_v25x/DialogueProjection.j || { echo "proyección $k distinta de v25x"; exit 1; }
done
DJ="$DLG scripts/dialogo_v25x/DialogueData.j scripts/v26m.py"
for d in a b; do
  mkdir -p $P/$d
  for V in $VS; do
    python3 -I scripts/v33m.py $(base $V)/war3map.j $P/$d/$V.j $DJ >> $P/$d.txt || exit 1
  done
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in $VS; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j
  $PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

for V in $VS; do
  B=TerrainDev-Titulo-$(base $V).w3x
  O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  $W mpq add $B war3map.j --file $V/war3map.j -o $P/c1.w3x > /dev/null || exit 1
  $W mpq add $P/c1.w3x war3map.wts --file $P/$V.wts -o $P/c2.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c2.w3x; } > $O
  for par in "war3map.j $V/war3map.j" "war3map.wts $P/$V.wts"; do
    set -- $par; $W extract $O "$1" -o $P/re > /dev/null && cmp -s $P/re $2 || { echo "$V: reextracción de $1 distinta"; exit 1; }
  done
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'},dif
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if n.lower()!='(attributes)'],(d['OnlyInA'],d['OnlyInB'])
print('$V: cambian j y wts')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33m-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33m-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33m-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
