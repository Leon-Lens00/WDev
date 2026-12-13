#!/bin/bash
# v35a (09/12/2026), sobre v34z (y v35a-8 sobre v34z-8): placas de la tienda antes que las de los hexágonos, pestañas
# estrechas, capas translúcidas sin escribir profundidad, textos centrados y «NUEVA» en ENEMIGOS.
# j: v35a.py; modelos: tienda_v35a.py (se reemplazan con el mismo nombre; sin objetos nuevos). Uso: hacer-v35a.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/s/070402625144/scratchpad/v35a-hacer
case $P in /tmp/claude-1000/s/070402625144/scratchpad/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
N=v35a-modelos; mkdir -p $N
python3 -I scripts/tienda_v35a.py $N > /dev/null || exit 1
python3 -I scripts/tienda_v35a.py $P/m > /dev/null || exit 1
for f in $N/*.mdl $N/*.blp; do cmp -s $f $P/m/$(basename $f) || { echo "$(basename $f): distinto en dos pasadas"; exit 1; }; done
MODS="TndPanel TndPanel1 TndPanel2 TndBoton TndMarca TndHitI0 TndHitI1 TndHitI2 TndHitC TndHitB TndHitP TndHitE0 TndHitE1"
for m in $MODS; do
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $N/$m.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $P/$m.mdx > /dev/null && cmp -s $P/$m.mdx $N/$m.mdx || { echo "$m: mdx distinto"; exit 1; }
done
NUEVOS=""; for m in $MODS; do NUEVOS="$NUEVOS $m.mdx"; done
for par in v34z:v35a:b391f289b77ce94bb6133ad658cc96a4a7f241204b36bbc18e6fbb34b9a4a66d v34z-8:v35a-8:4d50296dd415e8707b7273af9a169d2de0f7b60e44caa6841e332581976c444b; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v35a.py $A/war3map.j $P/a.j | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v35a.py $A/war3map.j $P/b.j > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  { printf "war3map.j\t%s\nwar3map.wts\t%s\n" "$V/war3map.j" "$P/$V.wts"
    for f in $NUEVOS; do printf "war3mapImported\\\\%s\t%s\n" $f "$N/$f"; done; } > $P/lista.tsv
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
esp={'war3map.j','war3map.wts'}|{'war3mapimported\\\\'+m.lower()+'.mdx' for m in '$MODS'.split()}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==0,(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
