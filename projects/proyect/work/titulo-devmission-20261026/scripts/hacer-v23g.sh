#!/bin/bash
# v23g (23/11/2026), tras jugar v23f: resultado de Mutación Evo con nombre y sitio por renglones, nombre del jefe más
# cerca de su barra, mutaciones al 35 % (comunes) / 50 % (élites) fuera de su categoría, todos los pulls iguales (calidad
# por suerte), dos barajas (armas y habilidades, 100 cada una), oro fijo de 200 por wave, daño de los enemigos -50 % y
# alcance de ataque según la escala del modelo. Cambia el j (v23g.py) y el w3u (objetos_v23g.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v23g-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
# w3u: el mismo en las dos bases.
$W extract TerrainDev-Titulo-v23f.w3x war3map.w3u -o $P/u0.w3u > /dev/null || exit 1
$W extract TerrainDev-Titulo-v23f-prueba.w3x war3map.w3u -o $P/u1.w3u > /dev/null || exit 1
cmp -s $P/u0.w3u $P/u1.w3u || { echo "w3u distinto entre bases"; exit 1; }
mkdir -p v23g
python3 -I scripts/objetos_v23g.py $T/classic-assets/Units $P/u0.w3u v23g/war3map.w3u v23g/medias.json > v23g/objetos.txt || exit 1
for par in "v23f c7d00eb54cbebe0ef227bc1d87df67d773e24508ab2a360f37ca15c7ff1ac971 v23g normal" \
           "v23f-prueba f1b913293df772dd30626b6a0f2b078e028d5e46bd1d5a49e071c50a4d7d6193 v23g-prueba prueba"; do
  set -- $par; v=$1; H=$2; N=$3; m=$4
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v23g.py $v/war3map.j $N/war3map.j v23g/medias.json $a || exit 1
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  $W mpq add $P/c0.w3x war3map.w3u --file v23g/war3map.w3u -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W extract $O war3map.w3u -o $P/reu > /dev/null && cmp -s $P/reu v23g/war3map.w3u || { echo "$N: reextracción del w3u distinta"; exit 1; }
  $W mpq bytes-diff $B $O > $P/$N-diff.txt
  printf '%s\n' '(attributes)' '(listfile)' war3map.j war3map.w3u > $P/permitidos.txt
  D=$(sed -n '/^payloads that differ/,/^$/p' $P/$N-diff.txt | tail -n +2 | awk 'NF{print $1}')
  X=$(echo "$D" | grep -vxFf $P/permitidos.txt | grep .)
  [ -z "$X" ] || { echo "$N: cambió algo más: $X"; exit 1; }
  sed -n '/^only in [AB]/,/^$/p' $P/$N-diff.txt | grep -v '^only in' | grep -q . && { echo "$N: miembros añadidos o perdidos"; exit 1; }
  echo "$N: difieren $(echo "$D" | grep -c .): $(echo $D)"
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v23g v23g-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
