#!/bin/bash
# v32i (05/12/2026): v32h + presentación del jefe en 3 elementos (jefe_fondo_v32i.py, v32i.py).
# Base: los mapas v32h (normal y -lan); cambian war3map.j, war3map.wts y war3mapImported\JefePresFondo.mdx.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32i-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
N=v32i; mkdir -p $N $N-lan
python3 -I scripts/jefe_fondo_v32i.py $N/JefePresFondo.mdl > /dev/null || exit 1
python3 -I scripts/jefe_fondo_v32i.py $P/b.mdl > /dev/null && cmp -s $P/b.mdl $N/JefePresFondo.mdl || { echo "mdl distinto en dos pasadas"; exit 1; }
node scripts/mdl_a_mdx.cjs $N/JefePresFondo.mdl $N/JefePresFondo.mdx | grep -q '"geosets":36,"geosetAnims":36,"materiales":9' || { echo "mdx"; exit 1; }
node scripts/mdl_a_mdx.cjs $N/JefePresFondo.mdl $P/b.mdx > /dev/null && cmp -s $P/b.mdx $N/JefePresFondo.mdx || { echo "mdx distinto en dos pasadas"; exit 1; }
for V in v32h v32h-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: el mapa no coincide con $V/war3map.j"; exit 1; }
done
python3 -I scripts/v32i.py v32h/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v32i.py v32h/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
python3 -I scripts/v32i.py v32h-lan/war3map.j $N-lan/war3map.j || exit 1
for j in $N/war3map.j $N-lan/war3map.j; do
  bash -c "$PJ $j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $j" | tail -8; exit 1; }
done
for V in $N $N-lan; do
  B=TerrainDev-Titulo-${V/v32i/v32h}.w3x; O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  cur=$B; k=0
  add() { k=$((k+1)); $W mpq add $cur "$1" --file "$2" -o $P/$V-c$k.w3x > /dev/null || exit 1
    case $cur in $P/*) rm -f -- $cur;; esac; cur=$P/$V-c$k.w3x; }
  printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3mapImported\\JefePresFondo.mdx\t%s\n" "$V/war3map.j" "$P/$V.wts" "$N/JefePresFondo.mdx" > $P/$V-lista.tsv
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
assert dif=={'war3map.j','war3map.wts','war3mapImported\\\\JefePresFondo.mdx'},sorted(dif)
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
