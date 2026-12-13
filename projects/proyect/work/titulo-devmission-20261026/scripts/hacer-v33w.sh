#!/bin/bash
# v33w (07/12/2026), sobre v33v: marco más doble, retrato a 209 px de alto y chat -selret N.
# j: scripts/v33w.py; modelos: scripts/seleccion_v33w.py (cambian SelMarco.mdx y SelMarco.blp).
# Uso: hacer-v33w.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33w-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
echo "68e71798d94c8e8dfc5b575953420909deaa8016fb0743f1ecc1c00aeed06bb0  TerrainDev-Titulo-v33v.w3x" | sha256sum -c --quiet || exit 1
$W extract TerrainDev-Titulo-v33v.w3x war3map.j -o $P/v33v.j > /dev/null && cmp -s $P/v33v.j v33v/war3map.j || { echo "v33v: j distinto"; exit 1; }
N=v33w-modelos; mkdir -p $N
python3 -I scripts/seleccion_v33w.py $N > /dev/null || exit 1
python3 -I scripts/seleccion_v33w.py $P/m > /dev/null || exit 1
CAMBIAN="SelMarco"
for m in SelPantalla SelMarco SelFondo SelSuelo SelPedestal SelHitCelda SelHitListo; do
  cmp -s $P/m/$m.mdl $N/$m.mdl || { echo "$m: mdl distinto en dos pasadas"; exit 1; }
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $N/$m.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $P/$m.mdx > /dev/null && cmp -s $P/$m.mdx $N/$m.mdx || { echo "$m: mdx distinto"; exit 1; }
  case " $CAMBIAN " in *" $m "*) ! cmp -s $N/$m.mdx v33v-modelos/$m.mdx || { echo "$m: debería cambiar"; exit 1; };;
    *) cmp -s $N/$m.mdx v33v-modelos/$m.mdx || { echo "$m: no debería cambiar"; exit 1; };; esac
done
cmp -s $P/m/SelMarco.blp $N/SelMarco.blp || { echo "SelMarco.blp distinto"; exit 1; }
python3 -I scripts/v33w.py v33v/war3map.j $P/a.j || exit 1
python3 -I scripts/v33w.py v33v/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p v33w; cp $P/a.j v33w/war3map.j
bash -c "$PJ v33w/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "v33w: pJASS correcto" || { echo "v33w: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
B=TerrainDev-Titulo-v33v.w3x; O=TerrainDev-Titulo-v33w.w3x; V=v33w
$W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
printf "war3map.j\t%s\nwar3map.wts\t%s\n" "$V/war3map.j" "$P/$V.wts" > $P/lista.tsv
for m in $CAMBIAN; do printf "war3mapImported\\\\%s.mdx\t%s\n" $m "$N/$m.mdx" >> $P/lista.tsv; done
printf "war3mapImported\\\\SelMarco.blp\t%s\n" "$N/SelMarco.blp" >> $P/lista.tsv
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
esp={'war3map.j','war3map.wts'}|{'war3mapimported\\\\%s.mdx'%m.lower() for m in '$CAMBIAN'.split()}|{'war3mapimported\\\\selmarco.blp'}
assert dif==esp,sorted(dif)
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if (n if isinstance(n,str) else n.get('Name','')).lower()!='(attributes)'],(d['OnlyInA'],d['OnlyInB'])
print('v33w: cambian', len(dif), 'archivos')" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
