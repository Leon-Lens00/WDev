#!/bin/bash
# v31o (05/12/2026): como v31n + v31o.py (colocación de interfaz en línea, textos una vez por pasada, guía detenida).
# -lan: v31o.py sobre v31n-lan/war3map.j.
# -lan como v31l.
# Variante -lan (lan_v30h…r + u + v + w + x + y + z + v31a).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v31o-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30x.w3x; N=v31o; mkdir -p $N $N-lan
echo "18f9bb1cb95d347e9607c9cf9fd542d518e8f8ed1ff0c81acd7dfb0ed61f6896  $B" | sha256sum -c --quiet || exit 1
$W mpq extract-all $B -o $P/x > /dev/null || exit 1
cmp -s $P/x/war3map.j v30x/war3map.j || { echo "la base no coincide con v30x/war3map.j"; exit 1; }
# Páginas con marco, modelo de página y unidad 'uidq'.
python3 -I scripts/guia_v31a.py $P/x/war3map.w3u $P/w3u0 > /dev/null || exit 1
python3 -I scripts/guia_v31a.py $P/x/war3map.w3u $P/w3u2 > /dev/null && cmp -s $P/w3u2 $P/w3u0 || { echo "w3u distinto en dos pasadas"; exit 1; }
# v31j: barras BarraC y unidad 'ubrc'.
python3 -I scripts/barras_v31m.py $P/w3u0 $P/war3map.w3u > /dev/null || exit 1
cp barras-v31m/BarraC.mdx $P/b1.mdx; cp barras-v31m/BarraJ.mdx $P/b2.mdx; cp barras-v31m/BarraC.blp $P/b1.blp
python3 -I scripts/barras_v31m.py $P/w3u0 $P/w3u3 > /dev/null && cmp -s $P/w3u3 $P/war3map.w3u && cmp -s $P/b1.mdx barras-v31m/BarraC.mdx && cmp -s $P/b1.blp barras-v31m/BarraC.blp && cmp -s $P/b2.mdx barras-v31m/BarraJ.mdx || { echo "barras distintas en dos pasadas"; exit 1; }
# Script.
python3 -I scripts/v31o.py v31n/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v31o.py v31n/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
python3 -I scripts/v31o.py v31n-lan/war3map.j $N-lan/war3map.j || exit 1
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
  { echo "war3map.j	$V/war3map.j"; echo "war3map.wts	$P/$V.wts"; echo "war3map.w3u	$P/war3map.w3u"
    printf 'war3mapImported\\GuiaPagina.mdx\tguia-v31a/GuiaPagina.mdx\n'
    printf 'war3mapImported\\BarraC.mdx\tbarras-v31m/BarraC.mdx\nwar3mapImported\\BarraC.blp\tbarras-v31m/BarraC.blp\nwar3mapImported\\BarraJ.mdx\tbarras-v31m/BarraJ.mdx\n'
    for f in guia-v31a/blp/Guia*.blp; do printf 'war3mapImported\\%s\t%s\n' "$(basename $f)" "$f"; done; } > $P/$V-lista.tsv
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
cambian={'war3map.j','war3map.wts','war3map.w3u'}|{'war3mapImported\\\\Guia%d_%d.blp'%(a,b) for a in range(1,8) for b in range(4)}
nuevos=sorted(['war3mapImported\\\\GuiaPagina.mdx','war3mapImported\\\\BarraC.mdx','war3mapImported\\\\BarraC.blp','war3mapImported\\\\BarraJ.mdx'])
assert dif==cambian,(sorted(dif^cambian))
assert d['OnlyInA']==[] and sorted(d['OnlyInB'])==nuevos,(d['OnlyInA'],d['OnlyInB'])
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
