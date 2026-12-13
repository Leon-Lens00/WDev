#!/bin/bash
# v34j (08/12/2026), sobre v34i (y v34j-8 sobre v34i-8): LISTO en gris/color sin nombres, entrada en negro con el
# portal naciendo y su sonido, interfaz que entra y sale deslizándose, nebulosa más pequeña y aparición del menú como
# el vídeo de Leon. j: scripts/v34j.py; panel partido y hexágonos blanco/vacío: scripts/seleccion_v34j.py; nebulosa:
# scripts/nebula_v34j.py; sonido: scripts/sonido_v34j.py; objetos: scripts/objetos_v34j.py. Uso: hacer-v34j.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
WC=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/WarcraftIII
VID="/home/snz/Vídeos/recording_2026-12-08_00.31.53.mp4"
P=/home/snz/.claude/jobs/0868f83b/tmp/v34j-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/btn $P/m
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B0=TerrainDev-Titulo-v34i.w3x
echo "5838fa488a52f892768031893be32c697931c87c7787c8480d267cb691c63a58  $B0" | sha256sum -c --quiet || exit 1
# Modelos, texturas, nebulosa y sonido (dos pasadas cada uno).
for n in SeigeEngine NagaMyrmidonRoyalGuard FrostWyrm ArmoredOge EvilIllidan Fetish FelHound FurbolgElder Chimaera Gargoyle PandarenBrewmaster; do
  ok=; for src in $B0 $WC/War3Patch.mpq $WC/War3x.mpq $WC/war3.mpq; do
    $W extract $src "ReplaceableTextures\\CommandButtons\\BTN$n.blp" -o $P/btn/$n.blp > /dev/null 2>&1 && { ok=1; break; }
  done; [ -n "$ok" ] || { echo "falta BTN$n"; exit 1; }
done
N=v34j-modelos; mkdir -p $N
python3 -I scripts/seleccion_v34j.py $N $P/btn > /dev/null || exit 1
python3 -I scripts/seleccion_v34j.py $P/m $P/btn > /dev/null || exit 1
for f in $N/*.mdl $N/*.blp; do cmp -s $f $P/m/$(basename $f) || { echo "$(basename $f): distinto en dos pasadas"; exit 1; }; done
NUEVOS="SelPantI.mdl SelPantA.mdl SelPantR.mdl MenHexBlanco.blp MenHexVacio.blp"
for f in $N/*.mdl $N/*.blp; do b=$(basename $f); case " $NUEVOS " in *" $b "*) continue;; esac
  [ $b = SelSuelo.mdl ] && { cmp -s $f v34c-modelos/$b || { echo "SelSuelo no es el de v34c"; exit 1; }; continue; }
  cmp -s $f v34g-modelos/$b || { echo "$b no debería cambiar"; exit 1; }; done
for b in SelPantI SelPantA SelPantR; do
  node scripts/mdl_a_mdx.cjs $N/$b.mdl $N/$b.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/$b.mdl $P/$b.mdx > /dev/null && cmp -s $P/$b.mdx $N/$b.mdx || { echo "$b: mdx distinto"; exit 1; }
done
$W extract $B0 "war3mapImported\\SelNebula.mdx" -o $P/neb.mdx > /dev/null && cmp -s $P/neb.mdx v33y-modelos/SelNebula.mdx || { echo "SelNebula del mapa no es la de v33y"; exit 1; }
python3 -I scripts/nebula_v34j.py $P/neb.mdx $N/SelNebula.mdx > /dev/null || exit 1
python3 -I scripts/nebula_v34j.py $P/neb.mdx $P/neb2.mdx > /dev/null && cmp -s $P/neb2.mdx $N/SelNebula.mdx || { echo "nebulosa: dos pasadas distintas"; exit 1; }
python3 -I scripts/sonido_v34j.py "$VID" $N/MenAparece.wav > /dev/null || exit 1
python3 -I scripts/sonido_v34j.py "$VID" $P/s2.wav > /dev/null && cmp -s $P/s2.wav $N/MenAparece.wav || { echo "sonido: dos pasadas distintas"; exit 1; }
for par in v34i:v34j:5838fa488a52f892768031893be32c697931c87c7787c8480d267cb691c63a58 v34i-8:v34j-8:5c2a4ca4879e8855c6cebacb8b674e6bda985a833cb35220a8edde3ccb670ead; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  case $V in *-8) OPT=--prueba8;; *) OPT=;; esac
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v34j.py $A/war3map.j $P/a.j $OPT | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v34j.py $A/war3map.j $P/b.j $OPT > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  for x in wts w3u w3b imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
  python3 -I scripts/objetos_v34j.py $P/in.w3u $P/$V.w3u $P/in.w3b $P/$V.w3b $P/in.imp $P/$V.imp > /dev/null || exit 1
  python3 -I scripts/objetos_v34j.py $P/in.w3u $P/o2.w3u $P/in.w3b $P/o2.w3b $P/in.imp $P/o2.imp > /dev/null || exit 1
  cmp -s $P/$V.w3u $P/o2.w3u && cmp -s $P/$V.w3b $P/o2.w3b && cmp -s $P/$V.imp $P/o2.imp || { echo "$V: objetos distintos en dos pasadas"; exit 1; }
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  { printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3u\t%s\nwar3map.w3b\t%s\nwar3map.imp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3u" "$P/$V.w3b" "$P/$V.imp"
    for f in SelPantI.mdx SelPantA.mdx SelPantR.mdx SelNebula.mdx MenHexBlanco.blp MenHexVacio.blp MenAparece.wav; do printf "war3mapImported\\\\%s\t%s\n" $f "$N/$f"; done; } > $P/lista.tsv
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
esp={'war3map.j','war3map.wts','war3map.w3u','war3map.w3b','war3map.imp','war3mapimported\\\\selnebula.mdx'}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and nuevos==sorted('war3mapimported\\\\'+n for n in ('selpanti.mdx','selpanta.mdx','selpantr.mdx','menhexblanco.blp','menhexvacio.blp','menaparece.wav')),(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
