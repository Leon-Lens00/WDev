#!/bin/bash
# v35p (09/12/2026), sobre v35o (y v35o-8, v35o-pistas): R entera, gotas hacia el jugador, maná 50, localizador de
# supervivientes (v35p.py); élites a la mitad, Q W E a 7 de maná y textos de la R (objetos_v35p.py).
# Uso: hacer-v35p.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/s/070402625144/scratchpad/v35p-hacer
case $P in /tmp/claude-1000/s/070402625144/scratchpad/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
for par in v35o:v35p:f3c8acec0f92a94da8c066c33e6d1532ad5d8b90ed9ed4c03b23abe5a944cf43 v35o-8:v35p-8:6a991bf0e9a4c3387423e780984ae06d54e97700d7450d89bfccc118ebf1d31b v35o-pistas:v35p-pistas:1d82d015c6f34baf7a4717af4ed8bb6a42d5b3f564b9e06081e50399c05e65f5; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v35p.py $A/war3map.j $P/a.j | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v35p.py $A/war3map.j $P/b.j > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  $W extract $B war3map.w3u -o $P/in.w3u > /dev/null || exit 1
  $W extract $B war3map.w3a -o $P/in.w3a > /dev/null || exit 1
  python3 -I scripts/objetos_v35p.py $P/in.w3u $P/$V.w3u $P/in.w3a $P/$V.w3a | sed "s/^/$V: /" || exit 1
  python3 -I scripts/objetos_v35p.py $P/in.w3u $P/b.w3u $P/in.w3a $P/b.w3a > /dev/null && cmp -s $P/$V.w3u $P/b.w3u && cmp -s $P/$V.w3a $P/b.w3a || { echo "$V: objetos distintos en dos pasadas"; exit 1; }
  { printf "war3map.j\t%s\nwar3map.wts\t%s\n" "$V/war3map.j" "$P/$V.wts"
    printf "war3map.w3u\t%s\n" "$P/$V.w3u"
    printf "war3map.w3a\t%s\n" "$P/$V.w3a"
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
esp={'war3map.j','war3map.wts','war3map.w3u','war3map.w3a'}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==0,(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
