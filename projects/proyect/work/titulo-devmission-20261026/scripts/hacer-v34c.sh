#!/bin/bash
# v34c (07/12/2026), sobre v34b: sin la niebla amarilla del mapa durante la selección y el menú (negra desde 6000) y
# suelo de 5600 × 4000. j: scripts/v34c.py; suelo: scripts/seleccion_v34c.py (sólo cambia SelSuelo.mdx; el script
# necesita los BTN, del mapa o de los MPQ del juego, sólo lectura). Sólo la variante normal. Uso: hacer-v34c.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
WC=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/WarcraftIII
P=/home/snz/.claude/jobs/0868f83b/tmp/v34c-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/btn
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v34b.w3x; O=TerrainDev-Titulo-v34c.w3x; V=v34c
echo "110cf6708f0ed8ed117ccfd17c1213635e1e5b1412024e279ace02a52ff74828  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/v34b.j > /dev/null && cmp -s $P/v34b.j v34b/war3map.j || { echo "v34b: j distinto"; exit 1; }
for n in SeigeEngine NagaMyrmidonRoyalGuard FrostWyrm ArmoredOge EvilIllidan Fetish FelHound FurbolgElder Chimaera Gargoyle PandarenBrewmaster; do
  ok=; for src in $B $WC/War3Patch.mpq $WC/War3x.mpq $WC/war3.mpq; do
    $W extract $src "ReplaceableTextures\\CommandButtons\\BTN$n.blp" -o $P/btn/$n.blp > /dev/null 2>&1 && { ok=1; break; }
  done; [ -n "$ok" ] || { echo "falta BTN$n"; exit 1; }
done
N=v34c-modelos; mkdir -p $N
python3 -I scripts/seleccion_v34c.py $N $P/btn > /dev/null || exit 1
python3 -I scripts/seleccion_v34c.py $P/m $P/btn > /dev/null || exit 1
for f in $N/*.mdl $N/*.blp; do cmp -s $f $P/m/$(basename $f) || { echo "$(basename $f): distinto en dos pasadas"; exit 1; }; done
for f in $N/*.mdl $N/*.blp; do b=$(basename $f); [ $b = SelSuelo.mdl ] && continue
  cmp -s $f v33z-modelos/$b || { echo "$b no debería cambiar"; exit 1; }; done
! cmp -s $N/SelSuelo.mdl v33z-modelos/SelSuelo.mdl || { echo "SelSuelo.mdl debería cambiar"; exit 1; }
node scripts/mdl_a_mdx.cjs $N/SelSuelo.mdl $N/SelSuelo.mdx > /dev/null || exit 1
node scripts/mdl_a_mdx.cjs $N/SelSuelo.mdl $P/SelSuelo.mdx > /dev/null && cmp -s $P/SelSuelo.mdx $N/SelSuelo.mdx || { echo "SelSuelo: mdx distinto"; exit 1; }
python3 -I scripts/v34c.py v34b/war3map.j $P/a.j || exit 1
python3 -I scripts/v34c.py v34b/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p $V; cp $P/a.j $V/war3map.j
bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
$W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3mapImported\\\\SelSuelo.mdx\t%s\n" "$V/war3map.j" "$P/$V.wts" "$N/SelSuelo.mdx" > $P/lista.tsv
cur=$B; k=0
while IFS=$'\t' read -r r f; do
  k=$((k+1)); $W mpq add $cur "$r" --file "$f" -o $P/c$k.w3x > /dev/null || exit 1
  case $cur in $P/*) rm -f -- $cur;; esac; cur=$P/c$k.w3x
done < $P/lista.tsv
{ head -c 512 $B; tail -c +513 $cur; } > $O
while IFS=$'\t' read -r r f; do
  $W extract $O "$r" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "reextracción de $r distinta"; exit 1; }
done < $P/lista.tsv
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3mapimported\\\\selsuelo.mdx'},sorted(dif)
assert d['OnlyInA']==[] and d['OnlyInB']==[],(d['OnlyInA'],d['OnlyInB'])
print('$V: cambian', sorted(dif))" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
