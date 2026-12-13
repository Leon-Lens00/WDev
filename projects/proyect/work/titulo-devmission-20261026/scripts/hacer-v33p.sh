#!/bin/bash
# v33p (07/12/2026), sobre v33o: 2 waves de 3 jefes (VP y el Santuario 3 waves de 3; la Torre igual), presentación
# con 3 jefes, un 50 % más de enemigos por fase, final directo al cuadro (sin 4 mejoras, sin estrellas ni cuadros de
# misión, MVP sin mejoras), sin subidas ni premios al cambiar de mapa (V33p_SinMapa), Disparo básico del color del
# jugador y el Santuario con la raza nueva tras el tramo. j: scripts/v33p.py. Cambian j y wts.
# Variantes: v33p, v33p-lan, v33p-mapa2 y v33p-tienda. Uso: hacer-v33p.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33p-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
ca0cb0993b5ad0da446a91c6d30f11233bc28eb14ad6d4c9ba3bf42642c92361  TerrainDev-Titulo-v33o.w3x
433dc2baa425c883d4e9c1a9530d32425e6ecf909fa710a7aa92f4866a2445c6  TerrainDev-Titulo-v33o-lan.w3x
fe6905f04c6cd1873dc9105f93444bfc3a63c9956d552448ababcc39e77200b1  TerrainDev-Titulo-v33o-mapa2.w3x
10f228d4bb8ea8c18131df5a2ac8fa83e54e36af0062078da630afa51076eb14  TerrainDev-Titulo-v33o-tienda.w3x
SUMS
base() { echo ${1/v33p/v33o}; }
VS="v33p v33p-lan v33p-mapa2 v33p-tienda"
for V in v33o v33o-lan v33o-mapa2 v33o-tienda; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  for V in $VS; do
    python3 -I scripts/v33p.py $(base $V)/war3map.j $P/$d/$V.j >> $P/$d.txt || exit 1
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
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33p-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33p-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33p-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
