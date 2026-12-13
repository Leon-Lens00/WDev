#!/bin/bash
# v33z (07/12/2026), sobre v33y: portal más atrás y grande, nebulosa centrada, salida con Walk por índice y zoom,
# vuelo de la cámara con el portal y menú de escenarios con hexágonos (icono del jefe final), al que se vuelve tras
# cada mapa. j: scripts/v33z.py; modelos y texturas: scripts/seleccion_v33z.py (cambia SelSuelo.mdx; nuevos
# MenHex*.blp, MenHexBrillo.blp, MenHitF0-6.mdx, MenHitC.mdx; iconos BTN del mapa o de los MPQ del juego, sólo
# lectura); objetos: scripts/objetos_v33z.py (destructibles de piel y war3map.imp). Sólo la variante normal.
# Uso: hacer-v33z.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
WC=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/WarcraftIII
P=/home/snz/.claude/jobs/0868f83b/tmp/v33z-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/btn
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v33y.w3x; O=TerrainDev-Titulo-v33z.w3x; V=v33z
echo "8fcf0c626de08b68ed96c8801ab73679229a390cb23a3138bff5d4c1b2e32d84  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/v33y.j > /dev/null && cmp -s $P/v33y.j v33y/war3map.j || { echo "v33y: j distinto"; exit 1; }
for n in SeigeEngine NagaMyrmidonRoyalGuard FrostWyrm ArmoredOge EvilIllidan Fetish FelHound FurbolgElder Chimaera Gargoyle PandarenBrewmaster; do
  ok=; for src in $B $WC/War3Patch.mpq $WC/War3x.mpq $WC/war3.mpq; do
    $W extract $src "ReplaceableTextures\\CommandButtons\\BTN$n.blp" -o $P/btn/$n.blp > /dev/null 2>&1 && { ok=1; break; }
  done; [ -n "$ok" ] || { echo "falta BTN$n"; exit 1; }
done
N=v33z-modelos; mkdir -p $N
python3 -I scripts/seleccion_v33z.py $N $P/btn > /dev/null || exit 1
python3 -I scripts/seleccion_v33z.py $P/m $P/btn > /dev/null || exit 1
for f in $N/*.mdl $N/*.blp; do cmp -s $f $P/m/$(basename $f) || { echo "$(basename $f): distinto en dos pasadas"; exit 1; }; done
NUEVOS="SelSuelo.mdx MenHitC.mdx MenHexBrillo.blp"
for i in 0 1 2 3 4 5 6; do NUEVOS="$NUEVOS MenHitF$i.mdx"; done
for e in 0 1 2 3 4 5 6 7 9 10 11 12; do NUEVOS="$NUEVOS MenHex$e.blp MenHexG$e.blp"; done
for m in SelSuelo MenHitC MenHitF0 MenHitF1 MenHitF2 MenHitF3 MenHitF4 MenHitF5 MenHitF6; do
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $N/$m.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $P/$m.mdx > /dev/null && cmp -s $P/$m.mdx $N/$m.mdx || { echo "$m: mdx distinto"; exit 1; }
done
! cmp -s $N/SelSuelo.mdx v33y-modelos/SelSuelo.mdx || { echo "SelSuelo.mdx debería cambiar"; exit 1; }
for f in SelFondo.blp SelSuelo.blp SelMarco.blp SelPedestal.blp; do cmp -s $N/$f v33y-modelos/$f || { echo "$f no debería cambiar"; exit 1; }; done
python3 -I scripts/v33z.py v33y/war3map.j $P/a.j || exit 1
python3 -I scripts/v33z.py v33y/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p $V; cp $P/a.j $V/war3map.j
bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
for x in wts w3b imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
python3 -I scripts/objetos_v33z.py $P/in.w3b $P/$V.w3b $P/in.imp $P/$V.imp > /dev/null || exit 1
python3 -I scripts/objetos_v33z.py $P/in.w3b $P/$V-2.w3b $P/in.imp $P/$V-2.imp > /dev/null || exit 1
cmp -s $P/$V.w3b $P/$V-2.w3b && cmp -s $P/$V.imp $P/$V-2.imp || { echo "objetos distintos en dos pasadas"; exit 1; }
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
{ printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3b\t%s\nwar3map.imp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3b" "$P/$V.imp"
  for f in $NUEVOS; do printf "war3mapImported\\\\%s\t%s\n" $f "$N/$f"; done; } > $P/lista.tsv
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
assert dif=={'war3map.j','war3map.wts','war3map.w3b','war3map.imp','war3mapimported\\\\selsuelo.mdx'},sorted(dif)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==33,(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
