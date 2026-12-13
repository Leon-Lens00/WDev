#!/bin/bash
# v33y (07/12/2026), sobre v33x: suelo y telón negros, nebulosa de la tienda girada de fondo ('usN0'), portal azul
# ('usG0') que nace al abrir y por el que entran los personajes al cerrar. j: scripts/v33y.py; modelos:
# scripts/seleccion_v33y.py (cambian SelSuelo.mdx/.blp y SelFondo.blp), scripts/mdx_rotar_eje.py (SelNebula.mdx desde
# NebulaV8\Nebula_PlusZ.mdx del mapa), SelPortal.mdx = BlueShimmeringPortal.mdx de ~/Documentos/Shimmering Portals.zip
# (sólo lectura); objetos: scripts/objetos_v33y.py. Sólo la variante normal. Uso: hacer-v33y.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33y-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v33x.w3x; O=TerrainDev-Titulo-v33y.w3x; V=v33y
echo "eb256137a6b3e816b1692122d9f64a6f1f5fba0071814dfa79aa328abdb9be9c  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/v33x.j > /dev/null && cmp -s $P/v33x.j v33x/war3map.j || { echo "v33x: j distinto"; exit 1; }
Z="/home/snz/Documentos/Shimmering Portals.zip"
echo "$(sha256sum "$Z" | cut -c1-64)" > $P/zip.sha
N=v33y-modelos; mkdir -p $N
python3 -I scripts/seleccion_v33y.py $N > /dev/null || exit 1
python3 -I scripts/seleccion_v33y.py $P/m > /dev/null || exit 1
for m in SelSuelo SelFondo; do
  cmp -s $P/m/$m.mdl $N/$m.mdl && cmp -s $P/m/$m.blp $N/$m.blp || { echo "$m: distinto en dos pasadas"; exit 1; }
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $N/$m.mdx > /dev/null || exit 1
  node scripts/mdl_a_mdx.cjs $N/$m.mdl $P/$m.mdx > /dev/null && cmp -s $P/$m.mdx $N/$m.mdx || { echo "$m: mdx distinto"; exit 1; }
done
cmp -s $N/SelFondo.mdx v33w-modelos/SelFondo.mdx || { echo "SelFondo.mdx no debería cambiar"; exit 1; }
! cmp -s $N/SelSuelo.mdx v33w-modelos/SelSuelo.mdx || { echo "SelSuelo.mdx debería cambiar"; exit 1; }
$W extract $B 'NebulaV8\Nebula_PlusZ.mdx' -o $P/neb.mdx > /dev/null || exit 1
python3 -I scripts/mdx_rotar_eje.py $P/neb.mdx $N/SelNebula.mdx > /dev/null || exit 1
python3 -I scripts/mdx_rotar_eje.py $P/neb.mdx $P/SelNebula.mdx > /dev/null && cmp -s $P/SelNebula.mdx $N/SelNebula.mdx || { echo "SelNebula: dos pasadas distintas"; exit 1; }
mkdir -p $P/zip && unzip -q -o "$Z" -d $P/zip || exit 1
cp "$P/zip/Shimmering Portals/BlueShimmeringPortal.mdx" $N/SelPortal.mdx
[ "$(sha256sum "$Z" | cut -c1-64)" = "$(cat $P/zip.sha)" ] || { echo "el zip cambió"; exit 1; }
python3 -I scripts/v33y.py v33x/war3map.j $P/a.j || exit 1
python3 -I scripts/v33y.py v33x/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
mkdir -p $V; cp $P/a.j $V/war3map.j
bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar el .w3x)"; rm -rf -- $P; exit 0; }
for x in wts w3u imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
python3 -I scripts/objetos_v33y.py $P/in.w3u $P/$V.w3u $P/in.imp $P/$V.imp > /dev/null || exit 1
python3 -I scripts/objetos_v33y.py $P/in.w3u $P/$V-2.w3u $P/in.imp $P/$V-2.imp > /dev/null || exit 1
cmp -s $P/$V.w3u $P/$V-2.w3u && cmp -s $P/$V.imp $P/$V-2.imp || { echo "objetos distintos en dos pasadas"; exit 1; }
python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
{ printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3u\t%s\nwar3map.imp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3u" "$P/$V.imp"
  for f in SelSuelo.mdx SelSuelo.blp SelFondo.blp SelNebula.mdx SelPortal.mdx; do printf "war3mapImported\\\\%s\t%s\n" $f "$N/$f"; done; } > $P/lista.tsv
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
assert dif=={'war3map.j','war3map.wts','war3map.w3u','war3map.imp','war3mapimported\\\\selsuelo.mdx','war3mapimported\\\\selsuelo.blp','war3mapimported\\\\selfondo.blp'},sorted(dif)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
assert d['OnlyInA']==[] and len(nuevos)==2,(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', nuevos)" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
echo salida 0
