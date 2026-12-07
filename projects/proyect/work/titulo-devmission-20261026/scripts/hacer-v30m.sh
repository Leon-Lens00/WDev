#!/bin/bash
# v30m (04/12/2026): sobre v30l. Evo enemiga 2+2+2+2 con conducta (23 cartas), tarjetas Evo en columna con colores
# por clase y grupo, 3 tarjetas de armas, cuadros de misión que se encogen a la derecha, panel izquierdo recolocado,
# pantalla de listos con marco DT3E y 5 s, mejoras del héroe con tier e iconos nativos, rescate con progreso
# (v30m.py, objetos_v30m.py). Variante -lan (lan_v30h + i + j + k + l + m).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v30m-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30l.w3x; N=v30m; mkdir -p $N $N-lan
echo "014286a967ed485933a88fa70d95b5c8bcf867030291bb4d4b428ea3c1b8f2c3  $B" | sha256sum -c --quiet || exit 1
$W mpq extract-all $B -o $P/x > /dev/null || exit 1
cmp -s $P/x/war3map.j v30l/war3map.j || { echo "la base no coincide con v30l/war3map.j"; exit 1; }
# Objetos (iconos) en dos pasadas iguales.
python3 -I scripts/objetos_v30m.py $P/x/war3map.w3b $N/war3map.w3b || exit 1
python3 -I scripts/objetos_v30m.py $P/x/war3map.w3b $P/dos.w3b > /dev/null && cmp -s $P/dos.w3b $N/war3map.w3b || { echo "w3b distinto en dos pasadas"; exit 1; }
# Script.
python3 -I scripts/v30m.py v30l/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v30m.py v30l/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
python3 -I scripts/lan_v30h.py $N/war3map.j $P/lan0.j > /dev/null || exit 1
python3 -I scripts/lan_v30i.py $P/lan0.j $P/lan1.j > /dev/null || exit 1
python3 -I scripts/lan_v30j.py $P/lan1.j $P/lan2.j > /dev/null || exit 1
python3 -I scripts/lan_v30k.py $P/lan2.j $P/lan3.j > /dev/null || exit 1
python3 -I scripts/lan_v30l.py $P/lan3.j $P/lan4.j > /dev/null || exit 1
python3 -I scripts/lan_v30m.py $P/lan4.j $N-lan/war3map.j || exit 1
for j in $N/war3map.j $N-lan/war3map.j; do
  bash -c "$PJ $j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $j" | tail -8; exit 1; }
done
# Mapas.
for V in $N $N-lan; do
  O=TerrainDev-Titulo-$V.w3x
  python3 -I scripts/nombre_version.py $P/x/war3map.wts $P/$V.wts $V || exit 1
  cur=$B; k=0
  add() { k=$((k+1)); $W mpq add $cur "$1" --file "$2" -o $P/$V-c$k.w3x > /dev/null || exit 1
    case $cur in $P/*) rm -f -- $cur;; esac; cur=$P/$V-c$k.w3x; }
  { echo "war3map.j	$V/war3map.j"; echo "war3map.wts	$P/$V.wts"; echo "war3map.w3b	$N/war3map.w3b"; } > $P/$V-lista.tsv
  while IFS=$'\t' read -r r f; do add "$r" "$f"; done < $P/$V-lista.tsv
  { head -c 512 $B; tail -c +513 $cur; } > $O
  rm -f -- $cur
  while IFS=$'\t' read -r r f; do
    $W extract $O "$r" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$V: reextracción de $r distinta"; exit 1; }
  done < $P/$V-lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
cambian={'war3map.j','war3map.wts','war3map.w3b'}
assert dif==cambian,(sorted(dif^cambian))
assert d['OnlyInA']==[] and d['OnlyInB']==[],(d['OnlyInA'],d['OnlyInB'])
print('$V: cambian',len(dif),'archivos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  ls -l $O | awk '{print $5, $9}'
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-$N-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-$N-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $N-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' $N-lan/map.cfg
rm -rf -- $P
echo salida 0
