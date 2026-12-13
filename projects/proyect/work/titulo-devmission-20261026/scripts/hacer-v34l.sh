#!/bin/bash
# v34l (08/12/2026), sobre v34k (y v34l-8 sobre v34k-8): sin bonus entre waves, espera a un tercio (≈10 s), Evo enemiga
# en tarjetas a la izquierda (también en la wave 1) y sin «Tus mejoras» ni pantalla de listos entre mapas.
# j: scripts/v34l.py; modelo EvoCuadro: scripts/cuadro_evo_v34l.py; unidad 'upmE': scripts/objetos_v34l.py.
# Uso: hacer-v34l.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
WC=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/WarcraftIII
P=/home/snz/.claude/jobs/90c94535/tmp/v34l-hacer
case $P in /home/snz/.claude/jobs/90c94535/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
N=v34l-modelos; mkdir -p $N $P/m
python3 -I scripts/cuadro_evo_v34l.py $N > /dev/null && python3 -I scripts/cuadro_evo_v34l.py $P/m > /dev/null || exit 1
cmp -s $N/EvoCuadro.mdl $P/m/EvoCuadro.mdl || { echo "EvoCuadro.mdl: distinto en dos pasadas"; exit 1; }
node scripts/mdl_a_mdx.cjs $N/EvoCuadro.mdl $N/EvoCuadro.mdx > /dev/null && node scripts/mdl_a_mdx.cjs $N/EvoCuadro.mdl $P/m/EvoCuadro.mdx > /dev/null || exit 1
cmp -s $N/EvoCuadro.mdx $P/m/EvoCuadro.mdx || { echo "EvoCuadro.mdx: distinto en dos pasadas"; exit 1; }
for par in v34k:v34l:69fbbba002113cb1731214d4f9675c8d94c400c064222daf70debf41d8236deb v34k-8:v34l-8:138bc8e7df130132cd531817aeb3a4d62b6b7b19fba952c7fa6d0e84dea05655; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  case $V in *-8) OPT=--prueba8;; *) OPT=;; esac
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v34l.py $A/war3map.j $P/a.j $OPT | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v34l.py $A/war3map.j $P/b.j $OPT > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  for x in wts w3u imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
  python3 -I scripts/objetos_v34l.py $P/in.w3u $P/$V.w3u $P/in.imp $P/$V.imp > /dev/null || exit 1
  python3 -I scripts/objetos_v34l.py $P/in.w3u $P/o2.w3u $P/in.imp $P/o2.imp > /dev/null || exit 1
  cmp -s $P/$V.w3u $P/o2.w3u && cmp -s $P/$V.imp $P/o2.imp || { echo "$V: objetos distintos en dos pasadas"; exit 1; }
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3u\t%s\nwar3map.imp\t%s\nwar3mapImported\\\\EvoCuadro.mdx\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3u" "$P/$V.imp" "$N/EvoCuadro.mdx" > $P/lista.tsv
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
esp={'war3map.j','war3map.wts','war3map.w3u','war3map.imp'}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and nuevos==['war3mapimported\\\\evocuadro.mdx'],(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entra', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
