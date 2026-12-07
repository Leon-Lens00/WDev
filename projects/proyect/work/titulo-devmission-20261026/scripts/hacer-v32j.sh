#!/bin/bash
# v32j (05/12/2026): v32i + icono fijo de misión, barras de enemigos en un modelo, chat nativo (barras_v32j.py,
# cuadro_mision_v32j.py, v32j.py). Base: los mapas v32i; cambian war3map.j, .wts, BarraC.mdx y MisCuadro.mdx.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32j-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
N=v32j; mkdir -p $N $N-lan
python3 -I scripts/barras_v32j.py $N > /dev/null || exit 1
python3 -I scripts/barras_v32j.py $P/b > /dev/null && cmp -s $P/b/BarraC.mdl $N/BarraC.mdl && cmp -s $P/b/BarraC.mdx $N/BarraC.mdx || { echo "barras distintas en dos pasadas"; exit 1; }
grep -c 'Anim "b[0-9]' $N/BarraC.mdl | grep -qx 253 || { echo "BarraC: no son 253 secuencias"; exit 1; }
python3 -I scripts/cuadro_mision_v32j.py v32g/MisCuadro.mdl $N/MisCuadro.mdl > /dev/null || exit 1
node scripts/mdl_a_mdx.cjs $N/MisCuadro.mdl $N/MisCuadro.mdx | grep -q 'BTNScroll' || { echo "MisCuadro mdx"; exit 1; }
node scripts/mdl_a_mdx.cjs $N/MisCuadro.mdl $P/m.mdx > /dev/null && cmp -s $P/m.mdx $N/MisCuadro.mdx || { echo "MisCuadro distinto en dos pasadas"; exit 1; }
for V in v32i v32i-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: el mapa no coincide con $V/war3map.j"; exit 1; }
done
python3 -I scripts/v32j.py v32i/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v32j.py v32i/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
python3 -I scripts/v32j.py v32i-lan/war3map.j $N-lan/war3map.j || exit 1
for j in $N/war3map.j $N-lan/war3map.j; do
  bash -c "$PJ $j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $j" | tail -8; exit 1; }
done
for V in $N $N-lan; do
  B=TerrainDev-Titulo-${V/v32j/v32i}.w3x; O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  cur=$B; k=0
  add() { k=$((k+1)); $W mpq add $cur "$1" --file "$2" -o $P/$V-c$k.w3x > /dev/null || exit 1
    case $cur in $P/*) rm -f -- $cur;; esac; cur=$P/$V-c$k.w3x; }
  printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3mapImported\\BarraC.mdx\t%s\nwar3mapImported\\MisCuadro.mdx\t%s\n" "$V/war3map.j" "$P/$V.wts" "$N/BarraC.mdx" "$N/MisCuadro.mdx" > $P/$V-lista.tsv
  while IFS=$'\t' read -r r f; do add "$r" "$f"; done < $P/$V-lista.tsv
  { head -c 512 $B; tail -c +513 $cur; } > $O
  case $cur in $P/*) rm -f -- $cur;; *) echo "ninguna pieza añadida"; exit 1;; esac
  while IFS=$'\t' read -r r f; do
    $W extract $O "$r" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$V: reextracción de $r distinta"; exit 1; }
  done < $P/$V-lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3mapImported\\\\BarraC.mdx','war3mapImported\\\\MisCuadro.mdx'},sorted(dif)
assert d['OnlyInA']==[] and d['OnlyInB']==[],(d['OnlyInA'],d['OnlyInB'])
print('$V: cambian',len(dif),'archivos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-$N-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-$N-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $N-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' $N-lan/map.cfg
rm -rf -- $P
echo salida 0
