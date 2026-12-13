#!/bin/bash
# v34g (08/12/2026), sobre v34f: selección en alto (760), sólo alejamiento al menú, efectos al preseleccionar y
# girados. j: scripts/v34g.py; suelo, aros y placas de clic: scripts/seleccion_v34g.py (cambian SelSuelo, SelPedestal,
# SelHitCelda y SelHitListo); rayo, llamarada y chispas girados con scripts/mdx_rotar_eje.py desde los Boss*.mdx del
# mapa (SelRayo, SelLlama, SelChispa); objetos: scripts/objetos_v34g.py. Sólo la variante normal. Uso: hacer-v34g.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
WC=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/WarcraftIII
P=/home/snz/.claude/jobs/0868f83b/tmp/v34g-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/btn $P/r
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v34f.w3x; O=TerrainDev-Titulo-v34g.w3x; V=v34g
echo "aae43ae8c77839a8a897282764562569bae151ac7c58e096c4ed296d8244cbef  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j v34f/war3map.j || { echo "v34f: j distinto"; exit 1; }
for n in SeigeEngine NagaMyrmidonRoyalGuard FrostWyrm ArmoredOge EvilIllidan Fetish FelHound FurbolgElder Chimaera Gargoyle PandarenBrewmaster; do
  ok=; for src in $B $WC/War3Patch.mpq $WC/War3x.mpq $WC/war3.mpq; do
    $W extract $src "ReplaceableTextures\\CommandButtons\\BTN$n.blp" -o $P/btn/$n.blp > /dev/null 2>&1 && { ok=1; break; }
  done; [ -n "$ok" ] || { echo "falta BTN$n"; exit 1; }
done
N=v34g-modelos; mkdir -p $N
python3 -I scripts/seleccion_v34g.py $N $P/btn > /dev/null || exit 1
python3 -I scripts/seleccion_v34g.py $P/m $P/btn > /dev/null || exit 1
for f in $N/*.mdl $N/*.blp; do cmp -s $f $P/m/$(basename $f) || { echo "$(basename $f): distinto en dos pasadas"; exit 1; }; done
CAMB="SelSuelo SelPedestal SelHitCelda SelHitListo"
for f in $N/*.mdl $N/*.blp; do b=$(basename $f); case " $CAMB " in *" ${b%.mdl} "*) [ ${b##*.} = mdl ] && continue;; esac
  cmp -s $f v34c-modelos/$b || { echo "$b no debería cambiar"; exit 1; }; done
for b in $CAMB; do
  ! cmp -s $N/$b.mdl v34c-modelos/$b.mdl || { echo "$b.mdl debería cambiar"; exit 1; }
  node scripts/mdl_a_mdx.cjs $N/$b.mdl $N/$b.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/$b.mdl $P/$b.mdx > /dev/null && cmp -s $P/$b.mdx $N/$b.mdx || { echo "$b: mdx distinto"; exit 1; }
done
for par in BossSoulBeam:SelRayo BossFlamestrike:SelLlama BossSpark:SelChispa; do o=${par%%:*}; d=${par##*:}
  $W extract $B "war3mapImported\\$o.mdx" -o $P/r/$o.mdx > /dev/null || exit 1
  python3 -I scripts/mdx_rotar_eje.py $P/r/$o.mdx $N/$d.mdx > /dev/null || exit 1
  python3 -I scripts/mdx_rotar_eje.py $P/r/$o.mdx $P/r/$d.mdx > /dev/null && cmp -s $N/$d.mdx $P/r/$d.mdx || { echo "$d: dos pasadas distintas"; exit 1; }
done
python3 -I scripts/v34g.py v34f/war3map.j $P/a.j || exit 1
python3 -I scripts/v34g.py v34f/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p $V; cp $P/a.j $V/war3map.j
bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
for x in wts w3u imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
python3 -I scripts/objetos_v34g.py $P/in.w3u $P/$V.w3u $P/in.imp $P/$V.imp > /dev/null || exit 1
python3 -I scripts/objetos_v34g.py $P/in.w3u $P/$V-2.w3u $P/in.imp $P/$V-2.imp > /dev/null || exit 1
cmp -s $P/$V.w3u $P/$V-2.w3u && cmp -s $P/$V.imp $P/$V-2.imp || { echo "objetos distintos en dos pasadas"; exit 1; }
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
{ printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3u\t%s\nwar3map.imp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3u" "$P/$V.imp"
  for f in SelSuelo SelPedestal SelHitCelda SelHitListo SelRayo SelLlama SelChispa; do printf "war3mapImported\\\\%s.mdx\t%s\n" $f "$N/$f.mdx"; done; } > $P/lista.tsv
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
esp={'war3map.j','war3map.wts','war3map.w3u','war3map.imp'}|{'war3mapimported\\\\%s.mdx'%n for n in ('selsuelo','selpedestal','selhitcelda','selhitlisto')}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and nuevos==['war3mapimported\\\\selchispa.mdx','war3mapimported\\\\selllama.mdx','war3mapimported\\\\selrayo.mdx'],(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
