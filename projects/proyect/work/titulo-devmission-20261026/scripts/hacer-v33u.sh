#!/bin/bash
# v33u (07/12/2026), sobre v33t: marco doble propio del retrato ('usM0', SelMarco.mdx/.blp) y cajas en 9 piezas.
# j: scripts/v33u.py; modelos: scripts/seleccion_v33u.py (cambia SelPantalla; entran SelMarco.mdx y .blp; el resto
# igual que v33t); objetos: scripts/objetos_v33u.py. Sólo la variante normal. Uso: hacer-v33u.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33u-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
echo "44bde361672acc1e97454fbb53dae02f16fbc9058e09f09327057930bcbec44c  TerrainDev-Titulo-v33t.w3x" | sha256sum -c --quiet || exit 1
$W extract TerrainDev-Titulo-v33t.w3x war3map.j -o $P/v33t.j > /dev/null && cmp -s $P/v33t.j v33t/war3map.j || { echo "v33t: j distinto"; exit 1; }
N=v33u-modelos; mkdir -p $N
python3 -I scripts/seleccion_v33u.py $N > /dev/null || exit 1
python3 -I scripts/seleccion_v33u.py $P/m > /dev/null || exit 1
for m in SelPantalla SelMarco SelFondo SelSuelo SelPedestal SelHitCelda SelHitListo; do
  cmp -s $P/m/$m.mdl $N/$m.mdl || { echo "$m: mdl distinto en dos pasadas"; exit 1; }
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $N/$m.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $P/$m.mdx > /dev/null && cmp -s $P/$m.mdx $N/$m.mdx || { echo "$m: mdx distinto"; exit 1; }
  case $m in SelPantalla) ! cmp -s $N/$m.mdx v33t-modelos/$m.mdx || { echo "$m: debería cambiar"; exit 1; };;
    SelMarco) ;; *) cmp -s $N/$m.mdx v33t-modelos/$m.mdx || { echo "$m: no debería cambiar"; exit 1; };; esac
done
cmp -s $P/m/SelMarco.blp $N/SelMarco.blp || { echo "SelMarco.blp distinto"; exit 1; }
python3 -I scripts/v33u.py v33t/war3map.j $P/a.j || exit 1
python3 -I scripts/v33u.py v33t/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p v33u; cp $P/a.j v33u/war3map.j
bash -c "$PJ v33u/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "v33u: pJASS correcto" || { echo "v33u: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
B=TerrainDev-Titulo-v33t.w3x; O=TerrainDev-Titulo-v33u.w3x; V=v33u
for x in wts w3u imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
python3 -I scripts/objetos_v33u.py $P/in.w3u $P/$V.w3u $P/in.imp $P/$V.imp > /dev/null || exit 1
python3 -I scripts/objetos_v33u.py $P/in.w3u $P/$V-2.w3u $P/in.imp $P/$V-2.imp > /dev/null || exit 1
cmp -s $P/$V.w3u $P/$V-2.w3u && cmp -s $P/$V.imp $P/$V-2.imp || { echo "objetos distintos en dos pasadas"; exit 1; }
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
{ printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3u\t%s\nwar3map.imp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3u" "$P/$V.imp"
  printf "war3mapImported\\\\SelPantalla.mdx\t%s\nwar3mapImported\\\\SelMarco.mdx\t%s\nwar3mapImported\\\\SelMarco.blp\t%s\n" \
    "$N/SelPantalla.mdx" "$N/SelMarco.mdx" "$N/SelMarco.blp"; } > $P/lista.tsv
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
assert dif=={'war3map.j','war3map.wts','war3map.w3u','war3map.imp','war3mapimported\\\\selpantalla.mdx'},sorted(dif)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==2,(d['OnlyInA'],nuevos)
print('v33u: cambian', len(dif), 'y entran', nuevos)" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
