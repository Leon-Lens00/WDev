#!/bin/bash
# v30k (03/12/2026): sobre v30j. Misiones por mapa (Destruir, Tomar zonas, Proteger, Caza, Contrarreloj) con nombre de
# su historia, Sin caídas con 3, supervivientes grandes, cristales/muestras de Evo, cuadro de la misión larga, armas MVP
# bajo la sobrecarga, baraja Evo de tarjetas y resultados tras la charla y más rápidos (v30k.py); unidades nDS0-1,
# nDB0-1, nDP0-2 e iconos DMB4-DMBA, DSP6 (objetos_v30k.py); tabla PuntTablaRush.blp (puntos_v30k.py).
# Variante -lan (lan_v30h + lan_v30i + lan_v30j + lan_v30k).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v30k-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30j.w3x; N=v30k; mkdir -p $N $N-lan
echo "c3687c85ba0e32b0976bf459134575816fb1aa0cc643759f8e38d5850e342987  $B" | sha256sum -c --quiet || exit 1
$W mpq extract-all $B -o $P/x > /dev/null || exit 1
cmp -s $P/x/war3map.j v30j/war3map.j || { echo "la base no coincide con v30j/war3map.j"; exit 1; }
# Unidades e iconos (dos pasadas iguales).
for k in 1 2; do
  mkdir -p $P/o$k
  python3 -I scripts/objetos_v30k.py $P/x/war3map.w3u $P/o$k/war3map.w3u $P/x/war3map.w3b $P/o$k/war3map.w3b > /dev/null || exit 1
done
cmp -s $P/o1/war3map.w3u $P/o2/war3map.w3u && cmp -s $P/o1/war3map.w3b $P/o2/war3map.w3b || { echo "objetos distintos en dos pasadas"; exit 1; }
O1=$P/o1
# Tabla de resultados del Rush (Pillow de plot-env).
PYP=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
$PYP scripts/puntos_v30k.py /home/snz/Documentos/ChatGPT/Proyect/work/tienda-prototipo-20261101/FRIZQT__.ttf $P/tex > /dev/null || exit 1
mkdir -p texturas/v30k; cp $P/tex/PuntTablaRush.blp $P/tex/PuntTablaRush.png texturas/v30k/
# La tabla nueva al war3map.imp (como los sonidos de v30h).
python3 -I - $P/x/war3map.imp $P/war3map.imp <<'E' || exit 1
import struct, sys
from pathlib import Path
imp = Path(sys.argv[1]).read_bytes()
v, n = struct.unpack_from('<II', imp, 0)
nuevo = 'war3mapImported\\PuntTablaRush.blp'
assert nuevo.encode() + b'\0' not in imp
Path(sys.argv[2]).write_bytes(struct.pack('<II', v, n + 1) + imp[8:] + bytes([13]) + nuevo.encode() + b'\0')
E
# Script.
python3 -I scripts/v30k.py v30j/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v30k.py v30j/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
python3 -I scripts/lan_v30h.py $N/war3map.j $P/lan0.j > /dev/null || exit 1
python3 -I scripts/lan_v30i.py $P/lan0.j $P/lan1.j > /dev/null || exit 1
python3 -I scripts/lan_v30j.py $P/lan1.j $P/lan2.j > /dev/null || exit 1
python3 -I scripts/lan_v30k.py $P/lan2.j $N-lan/war3map.j || exit 1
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
  { echo "war3map.j	$V/war3map.j"; echo "war3map.wts	$P/$V.wts"; echo "war3map.w3u	$O1/war3map.w3u"; echo "war3map.w3b	$O1/war3map.w3b"; echo "war3map.imp	$P/war3map.imp"
    echo "war3mapImported\\PuntTablaRush.blp	texturas/v30k/PuntTablaRush.blp"; } > $P/$V-lista.tsv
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
cambian={'war3map.j','war3map.wts','war3map.w3u','war3map.w3b','war3map.imp'}
assert dif==cambian,(sorted(dif^cambian))
nuevos=[x if isinstance(x,str) else x.get('Name') for x in d['OnlyInB']]
assert d['OnlyInA']==[] and nuevos==['war3mapImported\\\\PuntTablaRush.blp'],(d['OnlyInA'],d['OnlyInB'])
print('$V: cambian',len(dif),'y 1 archivo nuevo')" || exit 1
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
