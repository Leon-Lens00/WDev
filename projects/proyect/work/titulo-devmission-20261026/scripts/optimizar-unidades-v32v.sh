#!/bin/bash
# optimizar-unidades-v32v.sh FUENTES SALIDA : modelos de unidad pesados para v32v/v32w (06/12, Leon: «lo que está para optimizar aplícalas»)
# FUENTES con: pw/ShodoPan.mdx (Panda Wars), ss/war3mapImported/{Hydra Silver,Furbolg Bone Elder}.mdx y ss/Hydra Silver.blp
# (Sanctuary), aaa/Modelo Leopardo/FootBallLeopardX_opt.mdx (Torre AAA), dc/_unnamed/block_301.mdx (Dark Citadel, MODL
# «DragonSpawnGreen», textura SideralTexture.blp = Sideral bebasaurio). Sin pérdida: soldar vértices idénticos; con pérdida
# acotada: quitar claves que la interpolación lineal reproduce (rotación 0,01 rad, posición 0,5) y la textura de la hidra a JPEG 85.
set -e
R=/home/snz/Documentos/Slendytubbies-WC3-recuperado-2026-10-09; N=$R/runtime-linux/node-v22.14.0-linux-x64/bin/node
NM=$R/Personajes-WC3-127b/migracion-linux/runtime/node_modules; S=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026/scripts
D=$S/optimizar-decorado-v32u; F=${1:?FUENTES}; O=${2:?SALIDA}; T=$(mktemp -d); mkdir -p "$O"
while IFS='|' read -r src dst; do
  $N $D/soldar.cjs $NM "$F/$src" $T/s.mdx
  $N $D/write.cjs $NM $T/s.mdx - "$O/$dst" 0.01 0.5
done <<'L'
pw/ShodoPan.mdx|ShodoPan.mdx
ss/war3mapImported/Hydra Silver.mdx|Hydra Silver.mdx
ss/war3mapImported/Furbolg Bone Elder.mdx|Furbolg Bone Elder.mdx
aaa/Modelo Leopardo/FootBallLeopardX_opt.mdx|FootBallLeopardX_opt.mdx
dc/_unnamed/block_301.mdx|SideralX2.mdx
L
$N $S/blp_rgba.cjs "$F/ss/Hydra Silver.blp" 0 $T/h.rgba >/dev/null
python3 -I -c "
import sys; sys.path.insert(0,'$S'); import blp_jpeg; from PIL import Image
im=Image.frombytes('RGBA',(256,256),open('$T/h.rgba','rb').read()); open('$O/Hydra Silver.blp','wb').write(blp_jpeg.blp_jpeg(im,85))"
rm -rf $T
