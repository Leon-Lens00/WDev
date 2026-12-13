#!/bin/bash
# v34k (08/12/2026), sobre v34j (y v34k-8 sobre v34j-8): 4 sonidos de aparición que se turnan, iconos fiables (pieza
# blanca aparte, sin cambiar pieles), sin huecos grises y velo semitransparente en los escenarios superados.
# j: scripts/v34k.py; velo MenHexHecho.blp: scripts/seleccion_v34k.py; objeto 'XMgr': scripts/objetos_v34k.py.
# Uso: hacer-v34k.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
WC=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/WarcraftIII
P=/home/snz/.claude/jobs/0868f83b/tmp/v34k-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/btn $P/m
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B0=TerrainDev-Titulo-v34j.w3x
echo "d3b58e2c337a25436e3dfc85b28e7d106aea0a8177276ed3ace42a330866bc5e  $B0" | sha256sum -c --quiet || exit 1
for n in SeigeEngine NagaMyrmidonRoyalGuard FrostWyrm ArmoredOge EvilIllidan Fetish FelHound FurbolgElder Chimaera Gargoyle PandarenBrewmaster; do
  ok=; for src in $B0 $WC/War3Patch.mpq $WC/War3x.mpq $WC/war3.mpq; do
    $W extract $src "ReplaceableTextures\\CommandButtons\\BTN$n.blp" -o $P/btn/$n.blp > /dev/null 2>&1 && { ok=1; break; }
  done; [ -n "$ok" ] || { echo "falta BTN$n"; exit 1; }
done
N=v34k-modelos; mkdir -p $N
python3 -I scripts/seleccion_v34k.py $N $P/btn > /dev/null || exit 1
python3 -I scripts/seleccion_v34k.py $P/m $P/btn > /dev/null || exit 1
for f in $N/*.mdl $N/*.blp; do b=$(basename $f); cmp -s $f $P/m/$b || { echo "$b: distinto en dos pasadas"; exit 1; }
  [ $b = MenHexHecho.blp ] && continue; cmp -s $f v34j-modelos/$b || { echo "$b no debería cambiar"; exit 1; }; done
for par in v34j:v34k:d3b58e2c337a25436e3dfc85b28e7d106aea0a8177276ed3ace42a330866bc5e v34j-8:v34k-8:433a80942fb5c462c6d348ea86bd6698439132a2e0b70357d03a0b88e7a51296; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  case $V in *-8) OPT=--prueba8;; *) OPT=;; esac
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v34k.py $A/war3map.j $P/a.j $OPT | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v34k.py $A/war3map.j $P/b.j $OPT > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  for x in wts w3b imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
  python3 -I scripts/objetos_v34k.py $P/in.w3b $P/$V.w3b $P/in.imp $P/$V.imp > /dev/null || exit 1
  python3 -I scripts/objetos_v34k.py $P/in.w3b $P/o2.w3b $P/in.imp $P/o2.imp > /dev/null || exit 1
  cmp -s $P/$V.w3b $P/o2.w3b && cmp -s $P/$V.imp $P/o2.imp || { echo "$V: objetos distintos en dos pasadas"; exit 1; }
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3b\t%s\nwar3map.imp\t%s\nwar3mapImported\\\\MenHexHecho.blp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3b" "$P/$V.imp" "$N/MenHexHecho.blp" > $P/lista.tsv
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
esp={'war3map.j','war3map.wts','war3map.w3b','war3map.imp'}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and nuevos==['war3mapimported\\\\menhexhecho.blp'],(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entra', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
