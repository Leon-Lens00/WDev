#!/bin/bash
# v30i (03/12/2026): sobre v30h. Misiones del Rush, armas MVP, maldiciones por jugador, jefes al 20 % de las técnicas y
# +75 %/jugador, First Blood por wave, marco del retrato de la charla y orden risa/insulto (v30i.py); marco 'DCH1',
# 20 iconos de misiones y maldiciones y 'Rdjv' +75 % (objetos_v30i.py). Variante -lan (lan_v30h.py + lan_v30i.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PYP=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
P=/tmp/claude-1000/v30i-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30h.w3x; N=v30i; mkdir -p $N $N-lan
echo "dd953899678a6dc1d9f936dcfa079ad6a299912b2ceff042c30b91fef82b9b78  $B" | sha256sum -c --quiet || exit 1
$W mpq extract-all $B -o $P/x > /dev/null || exit 1
cmp -s $P/x/war3map.j v30h/war3map.j || { echo "la base no coincide con v30h/war3map.j"; exit 1; }
# Objetos e imports (dos pasadas iguales).
for k in 1 2; do
  mkdir -p $P/o$k
  $PYP -I scripts/objetos_v30i.py charla-v30e/CharlaCaja.png $P/x/war3map.w3b $P/o$k/war3map.w3b $P/x/war3map.imp $P/o$k/war3map.imp \
    $P/x/war3map.w3q $P/o$k/war3map.w3q $P/o$k/tex > /dev/null || exit 1
done
for f in war3map.w3b war3map.imp war3map.w3q tex/CharlaMarco.blp; do cmp -s $P/o1/$f $P/o2/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
O1=$P/o1
# Script.
python3 -I scripts/v30i.py v30h/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v30i.py v30h/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
python3 -I scripts/lan_v30h.py $N/war3map.j $P/lan0.j > /dev/null || exit 1
python3 -I scripts/lan_v30i.py $P/lan0.j $N-lan/war3map.j || exit 1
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
  { echo "war3map.j	$V/war3map.j"; echo "war3map.wts	$P/$V.wts"; echo "war3map.w3b	$O1/war3map.w3b"
    echo "war3map.imp	$O1/war3map.imp"; echo "war3map.w3q	$O1/war3map.w3q"
    echo "war3mapImported\\CharlaMarco.blp	$O1/tex/CharlaMarco.blp"; } > $P/$V-lista.tsv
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
cambian={'war3map.j','war3map.wts','war3map.w3b','war3map.imp','war3map.w3q'}
assert dif==cambian,(sorted(dif^cambian))
assert d['OnlyInA']==[] and [x.lower() for x in d['OnlyInB']]==['war3mapimported\\\\charlamarco.blp'],(d['OnlyInA'],d['OnlyInB'])
print('$V: cambian',len(dif),'y entra',d['OnlyInB'][0])" || exit 1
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
