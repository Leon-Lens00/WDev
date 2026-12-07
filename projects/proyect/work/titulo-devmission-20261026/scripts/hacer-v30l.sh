#!/bin/bash
# v30l (03/12/2026): sobre v30k. Fuego de misión por colores (morado Destruir/Caza, azul Rescate, verde Proteger, dorado
# Zonas: fuego_colores_v30l.cjs + efectos_v30l.py), iconos de indicadores corregidos, cuadros de misión arriba sin
# pisar la barra del héroe, armas MVP y resumen toda la wave, tarjetas Evo con valores y sin Caparazón espinoso
# (v30l.py). Variante -lan (lan_v30h + i + j + k + l).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
VIS=$T/marinos_audit/tools/node_modules/mdx-m3-viewer
PYP=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
G=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/WarcraftIII
P=/tmp/claude-1000/v30l-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30k.w3x; N=v30l; mkdir -p $N $N-lan
echo "20a688d69375f5205f156986d30c9a47623247561b8b9981017c09dd1fad3d07  $B" | sha256sum -c --quiet || exit 1
$W mpq extract-all $B -o $P/x > /dev/null || exit 1
cmp -s $P/x/war3map.j v30k/war3map.j || { echo "la base no coincide con v30k/war3map.j"; exit 1; }
# Fuego de colores: textura en gris y 4 copias del modelo (dos pasadas iguales).
$W extract $G/War3x.mpq 'Textures\LavaLump2.blp' -o $P/LavaLump2.blp > /dev/null || exit 1
for k in 1 2; do
  mkdir -p $P/f$k
  $PYP scripts/efectos_v30l.py $P/LavaLump2.blp $P/f$k/LavaLump2Gris.blp $P/f$k/LavaLump2Gris.png > /dev/null 2>&1 || exit 1
  node scripts/fuego_colores_v30l.cjs $VIS $P/x/war3mapImported/FountainOfSouls.mdx $P/f$k > /dev/null || exit 1
done
for f in LavaLump2Gris.blp FountainOfSoulsMorado.mdx FountainOfSoulsAzul.mdx FountainOfSoulsVerde.mdx FountainOfSoulsOro.mdx; do
  cmp -s $P/f1/$f $P/f2/$f || { echo "$f distinto en dos pasadas"; exit 1; }
done
mkdir -p efectos/v30l; cp $P/f1/* efectos/v30l/
NUEVOS="LavaLump2Gris.blp FountainOfSoulsMorado.mdx FountainOfSoulsAzul.mdx FountainOfSoulsVerde.mdx FountainOfSoulsOro.mdx"
python3 -I - $P/x/war3map.imp $P/war3map.imp $NUEVOS <<'E' || exit 1
import struct, sys
from pathlib import Path
imp = Path(sys.argv[1]).read_bytes()
v, n = struct.unpack_from('<II', imp, 0)
extra = b''
for f in sys.argv[3:]:
    nuevo = ('war3mapImported\\' + f).encode()
    assert nuevo + b'\0' not in imp
    extra += bytes([13]) + nuevo + b'\0'
Path(sys.argv[2]).write_bytes(struct.pack('<II', v, n + len(sys.argv[3:])) + imp[8:] + extra)
E
# Script.
python3 -I scripts/v30l.py v30k/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v30l.py v30k/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
python3 -I scripts/lan_v30h.py $N/war3map.j $P/lan0.j > /dev/null || exit 1
python3 -I scripts/lan_v30i.py $P/lan0.j $P/lan1.j > /dev/null || exit 1
python3 -I scripts/lan_v30j.py $P/lan1.j $P/lan2.j > /dev/null || exit 1
python3 -I scripts/lan_v30k.py $P/lan2.j $P/lan3.j > /dev/null || exit 1
python3 -I scripts/lan_v30l.py $P/lan3.j $N-lan/war3map.j || exit 1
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
  { echo "war3map.j	$V/war3map.j"; echo "war3map.wts	$P/$V.wts"; echo "war3map.imp	$P/war3map.imp"
    for f in $NUEVOS; do echo "war3mapImported\\$f	efectos/v30l/$f"; done; } > $P/$V-lista.tsv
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
cambian={'war3map.j','war3map.wts','war3map.imp'}
assert dif==cambian,(sorted(dif^cambian))
nuevos=sorted(x if isinstance(x,str) else x.get('Name') for x in d['OnlyInB'])
esper=sorted('war3mapImported\\\\'+f for f in '$NUEVOS'.split())
assert d['OnlyInA']==[] and nuevos==esper,(d['OnlyInA'],nuevos)
print('$V: cambian',len(dif),'y',len(nuevos),'archivos nuevos')" || exit 1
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
