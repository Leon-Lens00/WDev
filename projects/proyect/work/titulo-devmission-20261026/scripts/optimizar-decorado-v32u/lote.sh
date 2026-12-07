#!/bin/bash
# lote.sh SALIDA : optimiza los modelos importados de Sanctuary Streets y Panda Wars (ajustar7)
R=/home/snz/Documentos/Slendytubbies-WC3-recuperado-2026-10-09; N=$R/runtime-linux/node-v22.14.0-linux-x64/bin/node
NM=$R/Personajes-WC3-127b/migracion-linux/runtime/node_modules; BL=$R/runtime-linux/blender-3.4.1-linux-x64/blender
S=${FUENTES:?carpeta con ss/ y pw/ extraídos}; O=$1; mkdir -p $O/j
# modelo  origen  ratios por geoset (1 = igual, 0 = quitar)  tolerancia de rotación (rad)
while read -r m src r tol; do
  [ -z "$m" ] && continue
  f="$S/$src/${m//_/ }"; [ -f "$f.mdx" ] || f="$S/$src/$m"
  if [ "$r" = 1 ]; then g=-; else
    $N /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026/scripts/optimizar-decorado-v32u/dump.cjs $NM "$f.mdx" $O/j/$m.json
    $BL --background --factory-startup --python /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026/scripts/optimizar-decorado-v32u/dec_blender.py -- $O/j/$m.json $O/j/$m.d.json $r 2>&1 | grep -q Traceback && { echo "fallo $m"; exit 1; }
    g=$O/j/$m.d.json; fi
  $N /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026/scripts/optimizar-decorado-v32u/write.cjs $NM "$f.mdx" $g "$O/$(basename "$f").mdx" $tol 0.5
done <<'L'
AncientG_StoneRing_A01 ss/war3mapImported 1,0.5 0
ChineseTree ss/war3mapImported 1,0,0.4 0
FancyGrass_A ss/war3mapImported 0.5 0
FancyGrass_B ss/war3mapImported 0.5 0
FancyGrass_C ss/war3mapImported 0.5 0
FancyGrass_D ss/war3mapImported 0.5 0
FancyGrass_E ss/war3mapImported 1 0
FancyStone_A ss/war3mapImported 0.5 0
FancyStone_C ss/war3mapImported 1 0
DiMianYanWu ss/war3mapImported 1 0.002
ShumuTree_A ss/war3mapImported 1 0.002
ShumuTree_B ss/war3mapImported 1 0.002
Spider_Web_01 ss/war3mapImported 1 0
Spider_Web_02 ss/war3mapImported 1 0
Archway1 pw 0.6 0
City_ColumnSemiCircle pw 1 0
City_ColumnDouble pw 1 0
City_ColumnSingle pw 1 0
L
