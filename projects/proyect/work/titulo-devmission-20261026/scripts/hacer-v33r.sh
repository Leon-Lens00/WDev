#!/bin/bash
# v33r (07/12/2026), sobre v33q: selección de personaje con la cámara horizontal (iconos abajo, personajes en el
# escenario, logo a la derecha, cuadro de datos a la izquierda). j: scripts/v33r.py; modelos y texturas:
# scripts/seleccion_v33r.py; unidades 'usP0'/'usF0' e imports: scripts/objetos_v33r.py. Vuelve ModeLogo.blp (de v14k).
# Cambian j, wts, w3u e imp; entran 10 archivos. Variantes: v33r, v33r-lan, v33r-mapa2 y v33r-tienda.
# Uso: hacer-v33r.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33r-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
fd82eee384e1efed17bb93e3e3673430c1c6a23b174b5565df28db704bebcaf0  TerrainDev-Titulo-v33q.w3x
5717664d7828d2e909d7469cf137e99a5a76dd2e0565f3f4f01da789b4f95c5e  TerrainDev-Titulo-v33q-lan.w3x
2086ffee24208622662c4cefad8d561de44aa0e5f8fbf4f532b516bdb6d936da  TerrainDev-Titulo-v33q-mapa2.w3x
bfa795955d53c5b2b30a9f4e8dbc384d9168352a1f365a3396104eacb126ba74  TerrainDev-Titulo-v33q-tienda.w3x
ff2a5165a9387f9583c4102be45166de205aa437ef516002ab73d3dc61a66d82  v14k-lan/x/war3mapImported/ModeLogo.blp
SUMS
base() { echo ${1/v33r/v33q}; }
VS="v33r v33r-lan v33r-mapa2 v33r-tienda"
N=v33r-modelos; mkdir -p $N
# Modelos y texturas: dos pasadas iguales.
python3 -I scripts/seleccion_v33r.py $N > /dev/null || exit 1
python3 -I scripts/seleccion_v33r.py $P/m > /dev/null || exit 1
MODS="SelPantalla SelFondo SelSuelo SelPedestal SelHitCelda SelHitListo"
for m in $MODS; do
  cmp -s $P/m/$m.mdl $N/$m.mdl || { echo "$m: mdl distinto en dos pasadas"; exit 1; }
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $N/$m.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $P/$m.mdx > /dev/null && cmp -s $P/$m.mdx $N/$m.mdx || { echo "$m: mdx distinto"; exit 1; }
done
for t in SelFondo SelSuelo SelPedestal; do cmp -s $P/m/$t.blp $N/$t.blp || { echo "$t.blp distinto"; exit 1; }; done
cp v14k-lan/x/war3mapImported/ModeLogo.blp $N/ModeLogo.blp
for V in v33q v33q-lan v33q-mapa2 v33q-tienda; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  for V in $VS; do
    python3 -I scripts/v33r.py $(base $V)/war3map.j $P/$d/$V.j >> $P/$d.txt || exit 1
  done
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in $VS; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

for V in $VS; do
  B=TerrainDev-Titulo-$(base $V).w3x
  O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  $W extract $B war3map.w3u -o $P/in.w3u > /dev/null || exit 1
  $W extract $B war3map.imp -o $P/in.imp > /dev/null || exit 1
  python3 -I scripts/objetos_v33r.py $P/in.w3u $P/$V.w3u $P/in.imp $P/$V.imp > /dev/null || exit 1
  python3 -I scripts/objetos_v33r.py $P/in.w3u $P/$V-2.w3u $P/in.imp $P/$V-2.imp > /dev/null || exit 1
  cmp -s $P/$V.w3u $P/$V-2.w3u && cmp -s $P/$V.imp $P/$V-2.imp || { echo "$V: objetos distintos en dos pasadas"; exit 1; }
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  cur=$B; k=0
  add() { k=$((k+1)); $W mpq add $cur "$1" --file "$2" -o $P/$V-c$k.w3x > /dev/null || exit 1
    case $cur in $P/*) rm -f -- $cur;; esac; cur=$P/$V-c$k.w3x; }
  printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3u\t%s\nwar3map.imp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3u" "$P/$V.imp" > $P/$V-lista.tsv
  for m in $MODS; do printf "war3mapImported\\\\%s.mdx\t%s\n" $m "$N/$m.mdx" >> $P/$V-lista.tsv; done
  for t in SelFondo SelSuelo SelPedestal ModeLogo; do printf "war3mapImported\\\\%s.blp\t%s\n" $t "$N/$t.blp" >> $P/$V-lista.tsv; done
  while IFS=$'\t' read -r r f; do add "$r" "$f"; done < $P/$V-lista.tsv
  { head -c 512 $B; tail -c +513 $cur; } > $O
  case $cur in $P/*) rm -f -- $cur;; *) echo "ninguna pieza añadida"; exit 1;; esac
  while IFS=$'\t' read -r r f; do
    $W extract $O "$r" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$V: reextracción de $r distinta"; exit 1; }
  done < $P/$V-lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3map.w3u','war3map.imp'},sorted(dif)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==10,(d['OnlyInA'],nuevos)
print('$V: cambian 4 archivos y entran',len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33r-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33r-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33r-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
