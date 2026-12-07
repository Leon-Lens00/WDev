#!/bin/bash
# preparar-memes-v32w.sh DC AAA SALIDA : archivos de la raza de la Torre (memes_v32w.py) y modelos optimizados como en
# optimizar-unidades-v32v.sh (soldar vértices idénticos; claves que la interpolación lineal reproduce: rotación 0,01 rad,
# posición 0,5). Leopardo y Sideral bebasaurio ya vienen optimizados de unidades-v32v; Paillán es un plano de 2 KB.
# DC = TD Dark Citadel v1.6d extraído (_unnamed), AAA = Torre - AAA!v1.9fL extraído (con nombres). Sólo lectura de ambos.
set -e
R=/home/snz/Documentos/Slendytubbies-WC3-recuperado-2026-10-09; N=$R/runtime-linux/node-v22.14.0-linux-x64/bin/node
NM=$R/Personajes-WC3-127b/migracion-linux/runtime/node_modules; S=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026/scripts
D=$S/optimizar-decorado-v32u; DC=${1:?DC}; AAA=${2:?AAA}; O=${3:?SALIDA}; T=$(mktemp -d)
python3 -I $S/memes_v32w.py "$DC" "$AAA" $S/../unidades-v32v $T/m > $T/log.txt
mkdir -p "$O"
for f in $T/m/*; do
  n=$(basename "$f")
  case $n in
    *.mdx) case $n in SideralX2.mdx|FootBallLeopardX_opt.mdx|Paillan.mdx) cp "$f" "$O/$n";;
             *) $N $D/soldar.cjs $NM "$f" $T/s.mdx > /dev/null; $N $D/write.cjs $NM $T/s.mdx - "$O/$n" 0.01 0.5 > /dev/null;; esac;;
    *) cp "$f" "$O/$n";;
  esac
done
grep -v '^[0-9a-f]\{12\} ' $T/log.txt
(cd "$O" && sha256sum $(ls | grep -v SHA256SUMS) > SHA256SUMS)
rm -rf -- "$T"
