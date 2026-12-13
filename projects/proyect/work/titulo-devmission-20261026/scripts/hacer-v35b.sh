#!/bin/bash
# v35b (09/12/2026), sobre v35a (y v35b-8 sobre v35a-8): capas de la tienda a distinta profundidad y sin NoDepthSet.
# v35b-pistas (sobre v35a): además placas de clic visibles (tienda en rojo, hexágonos en verde) y aviso de qué placa
# recibe cada clic. j: v35b.py [pistas]; modelos: tienda_v35b.py [pistas]. Uso: hacer-v35b.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/s/070402625144/scratchpad/v35b-hacer
case $P in /tmp/claude-1000/s/070402625144/scratchpad/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
N=v35b-modelos; mkdir -p $N
for d in "" pistas; do
  python3 -I scripts/tienda_v35b.py $N/$d $d > /dev/null || exit 1
  python3 -I scripts/tienda_v35b.py $P/m$d $d > /dev/null || exit 1
  for f in $N/$d/*.mdl $N/$d/*.blp; do cmp -s $f $P/m$d/$(basename $f) || { echo "$d $(basename $f): distinto en dos pasadas"; exit 1; }; done
done
MODSP="TndHitI0 TndHitI1 TndHitI2 TndHitC TndHitB TndHitP TndHitE0 TndHitE1 MenHitF0 MenHitF1 MenHitF2 MenHitF3 MenHitF4 MenHitF5 MenHitF6 MenHitC"
MODS="TndPanel TndPanel1 TndPanel2 TndBoton TndMarca TndHitI0 TndHitI1 TndHitI2 TndHitC TndHitB TndHitP TndHitE0 TndHitE1"
for m in $MODS; do
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $N/$m.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $P/$m.mdx > /dev/null && cmp -s $P/$m.mdx $N/$m.mdx || { echo "$m: mdx distinto"; exit 1; }
done
for m in $MODSP; do
  node scripts/mdl_a_mdx.cjs $N/pistas/$m.mdl $N/pistas/$m.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/pistas/$m.mdl $P/$m.p.mdx > /dev/null && cmp -s $P/$m.p.mdx $N/pistas/$m.mdx || { echo "pistas $m: mdx distinto"; exit 1; }
done
for par in v35a:v35b:3f8744176d6ab9fbf717110177de4c47db70d6ca09b37966efa587ae79a27a58 v35a-8:v35b-8:d219783db1b360d794a9b73ec3ba30b1584f829fc26759c5c39edb7f08072439 v35a:v35b-pistas:3f8744176d6ab9fbf717110177de4c47db70d6ca09b37966efa587ae79a27a58; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  case $V in *-pistas) MODO=pistas; LM="TndPanel TndPanel1 TndPanel2 TndBoton TndMarca";; *) MODO=""; LM="$MODS";; esac
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v35b.py $A/war3map.j $P/a.j $MODO | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v35b.py $A/war3map.j $P/b.j $MODO > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  { printf "war3map.j\t%s\nwar3map.wts\t%s\n" "$V/war3map.j" "$P/$V.wts"
    for m in $LM; do printf "war3mapImported\\\\%s.mdx\t%s\n" $m "$N/$m.mdx"; done
    [ -n "$MODO" ] && for m in $MODSP; do printf "war3mapImported\\\\%s.mdx\t%s\n" $m "$N/pistas/$m.mdx"; done; } > $P/lista.tsv
  cur=$B; k=0
  while IFS=$'\t' read -r r f; do
    k=$((k+1)); $W mpq add $cur "$r" --file "$f" -o $P/c$k.w3x > /dev/null || exit 1
    case $cur in $P/*) rm -f -- $cur;; esac; cur=$P/c$k.w3x
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $cur; } > $O; rm -f -- $cur
  while IFS=$'\t' read -r r f; do
    $W extract $O "$r" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "reextracción de $r distinta"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
esp={'war3map.j','war3map.wts'}|{'war3mapimported\\\\'+m.lower()+'.mdx' for m in ('$LM $MODSP' if '$MODO' else '$LM').split()}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==0,(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
