#!/bin/bash
# v36c (11/12/2026), sobre v36b: 11 memes de TD Dark Citadel v1.6d como variantes en la Torre (v36c.py, objetos_v36c.py).
# Variantes: v36c y v36c-torre (prueba: directo a la Torre con todas las mejoras).
# Uso: hacer-v36b.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/s/070402625144/scratchpad/v36c-hacer
case $P in /tmp/claude-1000/s/070402625144/scratchpad/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
M=modelos/memes-v36b
for par in v36b:v36c:261582fefacbe541b61a727a609fdb06009f7270bde4c8f7ddaa2e13dbf365b8 v36b-torre:v36c-torre:ac2c520575f41a1b01bcb709964e45029760f23d1c21b6d042051c1aa28d4ece; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v36c.py $A/war3map.j $P/a.j | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v36c.py $A/war3map.j $P/b.j > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  $W extract $B war3map.w3u -o $P/in.w3u > /dev/null || exit 1
  python3 -I scripts/objetos_v36c.py $P/in.w3u $P/$V.w3u | sed "s/^/$V: /" || exit 1
  python3 -I scripts/objetos_v36c.py $P/in.w3u $P/b.w3u > /dev/null && cmp -s $P/$V.w3u $P/b.w3u || { echo "$V: objetos distintos en dos pasadas"; exit 1; }
  { printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3u\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3u"
    for m in Yoshi Pikachu Waluigi Patricio Cactuar Plok Spooky PolishCow Billy Diablo Loli; do printf "war3mapImported\\\\Meme%s.mdx\t%s\n" $m $M/Meme$m.mdx; done
    for x in YoshiTextTeamColor2 Pikachu Waluigi Patrick Plok billy1 Demon hair3 lfac2 b; do printf "%s.blp\t%s\n" $x $M/$x.blp; done
  } > $P/lista.tsv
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
esp={'war3map.j','war3map.wts','war3map.w3u'}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
q=['war3mapimported\\\\meme%s.mdx'%m.lower() for m in 'Yoshi Pikachu Waluigi Patricio Cactuar Plok Spooky PolishCow Billy Diablo Loli'.split()]+['%s.blp'%x.lower() for x in 'YoshiTextTeamColor2 Pikachu Waluigi Patrick Plok billy1 Demon hair3 lfac2 b'.split()]
assert d['OnlyInA']==[] and nuevos==sorted(q),(d['OnlyInA'],sorted(set(nuevos)^set(q)))
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
