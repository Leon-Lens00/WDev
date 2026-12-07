#!/bin/bash
# v33n (07/12/2026), sobre v33m (jugada 2 h sin cierre): escala de las comunes/élites con modelo de jefe (tipo real en
# usca/ussc), iconos de jefe de ESD en adelante, Pozo del Sol defendible en el tramo 2 de VP, muestras fuera del agua
# profunda y radio 250, puertas de Overcraft abiertas, indicadores de una pieza y decorado de la Torre como el original
# (torre_v33n.py). j: scripts/v33n.py; w3u y w3b: scripts/objetos_v33n.py. Cambian j, wts, w3u y w3b.
# Variantes: v33n, v33n-lan, v33n-mapa2 y v33n-tienda. Uso: hacer-v33n.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
META=$T/classic-assets/Units/UnitMetaData.slk
P=/home/snz/.claude/jobs/0868f83b/tmp/v33n-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
8670450aa5e4b20892195acd6c63277134951242a2b63e21912a933149f91305  TerrainDev-Titulo-v33m.w3x
5da7b85ec7c9cd517a134566e7b909e120cd8cf43ae0995d3b574096793147bc  TerrainDev-Titulo-v33m-lan.w3x
f4d1c96f298ff66d6d0dba076f8bd0089064b3a6e5713fde2b901b2613d6f14b  TerrainDev-Titulo-v33m-mapa2.w3x
aebf5fbacd2f011ad7a967b852ccae4fd5b3a1905e7012179c90d5121fb40f27  TerrainDev-Titulo-v33m-tienda.w3x
SUMS
base() { echo ${1/v33n/v33m}; }
VS="v33n v33n-lan v33n-mapa2 v33n-tienda"
for V in v33m v33m-lan v33m-mapa2 v33m-tienda; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
  for f in w3u w3b; do $W extract TerrainDev-Titulo-$V.w3x war3map.$f -o $P/$V.$f > /dev/null || exit 1; done
done
for d in a b; do
  mkdir -p $P/$d
  for V in $VS; do
    B=$(base $V)
    python3 -I scripts/torre_v33n.py puntos/viaje-zonas-v32u.json $B/war3map.j $P/$d/$V-torre.j $P/$d/$V-torre.json >> $P/$d.txt || exit 1
    python3 -I scripts/v33n.py $B/war3map.j $P/$d/$V.j $P/$d/$V-torre.j >> $P/$d.txt || exit 1
    python3 -I scripts/objetos_v33n.py $P/$B.w3u $P/$d/$V.w3u $P/$B.w3b $P/$d/$V.w3b $META >> $P/$d.txt || exit 1
  done
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in $VS; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j; cp $P/a/$V.w3u $V/war3map.w3u; cp $P/a/$V.w3b $V/war3map.w3b; cp $P/a/$V-torre.json $V/torre.json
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
  $W mpq add $P/c2.w3x war3map.w3u --file $V/war3map.w3u -o $P/c3.w3x > /dev/null || exit 1
  $W mpq add $P/c3.w3x war3map.w3b --file $V/war3map.w3b -o $P/c4.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c4.w3x; } > $O
  for par in "war3map.j $V/war3map.j" "war3map.wts $P/$V.wts" "war3map.w3u $V/war3map.w3u" "war3map.w3b $V/war3map.w3b"; do
    set -- $par; $W extract $O "$1" -o $P/re > /dev/null && cmp -s $P/re $2 || { echo "$V: reextracción de $1 distinta"; exit 1; }
  done
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3map.w3u','war3map.w3b'},dif
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if n.lower()!='(attributes)'],(d['OnlyInA'],d['OnlyInB'])
print('$V: cambian j, wts, w3u y w3b')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33n-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33n-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33n-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
