#!/bin/bash
# v30u (04/12/2026): sobre v30t. Guía del modo viaje (7 páginas, 28 BLP de 512x256) antes de la selección,
# selección 3 min que baja a 1 min, sin «Maldición del mapa:» vacía, «Armas · acumulable» en dorado (v30u.py,
# guia_v30u.py). Variante -lan (lan_v30h…r + u).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v30u-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30t.w3x; N=v30u; mkdir -p $N $N-lan
echo "f9c0f42aaaaf7e10e640f0232725d217ff233565e4b85d9e40e209ac4a6a02fa  $B" | sha256sum -c --quiet || exit 1
$W mpq extract-all $B -o $P/x > /dev/null || exit 1
cmp -s $P/x/war3map.j v30t/war3map.j || { echo "la base no coincide con v30t/war3map.j"; exit 1; }
# Objetos (iconos) en dos pasadas iguales.
python3 -I scripts/guia_v30u.py $P/x/war3map.w3b $N/war3map.w3b || exit 1
python3 -I scripts/guia_v30u.py $P/x/war3map.w3b $P/dos.w3b > /dev/null && cmp -s $P/dos.w3b $N/war3map.w3b || { echo "w3b distinto en dos pasadas"; exit 1; }
# Script.
python3 -I scripts/v30u.py v30t/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v30u.py v30t/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
python3 -I scripts/lan_v30h.py $N/war3map.j $P/lan0.j > /dev/null || exit 1
python3 -I scripts/lan_v30i.py $P/lan0.j $P/lan1.j > /dev/null || exit 1
python3 -I scripts/lan_v30j.py $P/lan1.j $P/lan2.j > /dev/null || exit 1
python3 -I scripts/lan_v30k.py $P/lan2.j $P/lan3.j > /dev/null || exit 1
python3 -I scripts/lan_v30l.py $P/lan3.j $P/lan4.j > /dev/null || exit 1
python3 -I scripts/lan_v30m.py $P/lan4.j $P/lan5.j > /dev/null || exit 1
python3 -I scripts/lan_v30n.py $P/lan5.j $P/lan6.j > /dev/null || exit 1
python3 -I scripts/lan_v30o.py $P/lan6.j $P/lan7.j > /dev/null || exit 1
python3 -I scripts/lan_v30p.py $P/lan7.j $P/lan8.j > /dev/null || exit 1
python3 -I scripts/lan_v30q.py $P/lan8.j $P/lan9.j > /dev/null || exit 1
python3 -I scripts/lan_v30r.py $P/lan9.j $P/lan10.j > /dev/null || exit 1
python3 -I scripts/lan_v30u.py $P/lan10.j $N-lan/war3map.j || exit 1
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
  { echo "war3map.j	$V/war3map.j"; echo "war3map.wts	$P/$V.wts"; echo "war3map.w3b	$N/war3map.w3b"
    for f in guia-v30u/blp/Guia*.blp; do printf 'war3mapImported\\%s\t%s\n' "$(basename $f)" "$f"; done; } > $P/$V-lista.tsv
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
nuevos={'war3mapImported\\\\Guia%d_%d.blp'%(a,b) for a in range(1,8) for b in range(4)}
assert d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(d['OnlyInA'],sorted(set(d['OnlyInB'])^nuevos))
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
