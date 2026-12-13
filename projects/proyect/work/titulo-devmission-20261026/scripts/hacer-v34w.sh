#!/bin/bash
# v34w (09/12/2026), sobre v34v (y v34w-8 sobre v34v-8): interfaz de la tienda en el menú de escenarios y R con 4
# niveles (recarga 90/75/60/45 s, 50 de maná). j: v34w.py + tienda_v34w.j + tienda_ui_v34w.j; modelos:
# tienda_v34w.py (TndPanel, TndBoton, TndMarca, placas TndHit*, TndFondo.blp); objetos: objetos_v34w.py (w3a, w3u,
# imp). Uso: hacer-v34w.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/s/070402625144/scratchpad/v34w-hacer
case $P in /tmp/claude-1000/s/070402625144/scratchpad/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
N=v34w-modelos; mkdir -p $N
python3 -I scripts/tienda_v34w.py $N > /dev/null || exit 1
python3 -I scripts/tienda_v34w.py $P/m > /dev/null || exit 1
for f in $N/*.mdl $N/*.blp; do cmp -s $f $P/m/$(basename $f) || { echo "$(basename $f): distinto en dos pasadas"; exit 1; }; done
MODS="TndPanel TndBoton TndMarca TndHitI0 TndHitI1 TndHitI2 TndHitC TndHitB"
for m in $MODS; do
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $N/$m.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $P/$m.mdx > /dev/null && cmp -s $P/$m.mdx $N/$m.mdx || { echo "$m: mdx distinto"; exit 1; }
done
NUEVOS="TndFondo.blp"; for m in $MODS; do NUEVOS="$NUEVOS $m.mdx"; done
for par in v34v:v34w:b04a596bf9129d233f0d37103fee2900372e77be01d3499fb02eed5fb346e78b v34v-8:v34w-8:7d7145d0fc523fbf6100e8fe9dc18d8108438bff3ddf49c9b56646aee5976a1f; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v34w.py $A/war3map.j $P/a.j | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v34w.py $A/war3map.j $P/b.j > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  for x in wts w3a w3u imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
  python3 -I scripts/objetos_v34w.py $P/in.w3a $P/$V.w3a $P/in.w3u $P/$V.w3u $P/in.imp $P/$V.imp > /dev/null || exit 1
  python3 -I scripts/objetos_v34w.py $P/in.w3a $P/o2.w3a $P/in.w3u $P/o2.w3u $P/in.imp $P/o2.imp > /dev/null || exit 1
  for x in w3a w3u imp; do cmp -s $P/$V.$x $P/o2.$x || { echo "$V: $x distinto en dos pasadas"; exit 1; }; done
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  { printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3a\t%s\nwar3map.w3u\t%s\nwar3map.imp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3a" "$P/$V.w3u" "$P/$V.imp"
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
esp={'war3map.j','war3map.wts','war3map.w3a','war3map.w3u','war3map.imp'}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==9,(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
