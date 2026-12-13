#!/bin/bash
# v34p (08/12/2026), sobre v34o (y v34p-8 sobre v34o-8): poderes estilo Mega Man X de Cairne (G, Q W E R, F).
# j: scripts/v34p.py + v34p_cairne_toque.j + v34p_cairne.j; botones: scripts/objetos_v34p.py. Uso: hacer-v34p.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/s/070402625144/scratchpad/v34p-hacer
case $P in /tmp/claude-1000/s/070402625144/scratchpad/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
for par in v34o:v34p:c00805806f6198406121fdaf449173da26e0ff59e649a0473f013cb7aff4dfc3 v34o-8:v34p-8:78144b8b7aaa0842f10e7681580c4bb6a0076d1ce58e02e06e7081f80d9c81f4; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  case $V in *-8) OPT=--prueba8;; *) OPT=;; esac
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v34p.py $A/war3map.j $P/a.j $OPT | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v34p.py $A/war3map.j $P/b.j $OPT > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  for x in wts w3a; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
  python3 -I scripts/objetos_v34p.py $P/in.w3a $P/$V.w3a > /dev/null || exit 1
  python3 -I scripts/objetos_v34p.py $P/in.w3a $P/o2.w3a > /dev/null || exit 1
  cmp -s $P/$V.w3a $P/o2.w3a || { echo "$V: objetos distintos en dos pasadas"; exit 1; }
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3a\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3a" > $P/lista.tsv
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
esp={'war3map.j','war3map.wts','war3map.w3a'}
assert dif==esp,sorted(dif^esp)
assert d['OnlyInA']==[] and d['OnlyInB']==[],(d['OnlyInA'],d['OnlyInB'])
print('$V: cambian', len(dif))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
