#!/bin/bash
# v23c (23/11/2026): enemigos de pattack130, uno por ronda (común, élite y jefe), con Matias y Maxmaso de Leon en las
# rondas 8 y 9 y los jefes del mismo tamaño. Objetos, modelos y texturas: scripts/enemigos_v23c.py; j: scripts/v23c.py.
# Bases: modelos/enemigos-base-v23c (del juego) y modelos/leon-v23c, con SHA256SUMS; texturas de pattack de la copia
# extraída en el scratchpad (bloques 40, 68, 69, 92, 107, comprobados por hash).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v23c-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
(cd modelos/enemigos-base-v23c && sha256sum -c --quiet SHA256SUMS) || exit 1
(cd modelos/leon-v23c && sha256sum -c --quiet SHA256SUMS) || exit 1
BL=$S/pattack/ext/_unnamed
(cd $BL && sha256sum -c --quiet) <<'SUMAS' || { echo "texturas de pattack distintas"; exit 1; }
c899cfd517c2b09c230d60914d63d88f5b04fe2bceaf8b1daeb611c1159f0188  block_40.blp
f6b5683516d561ed243be2390b4f9367c7051daa0855a07c4ef043fcf52c71d3  block_68.blp
cafcacbd2866d21119b2ac9e8675b7304ae9dcdce7bcaf204dea5a413bcc59d3  block_69.blp
a17149bb728e3a56bb85196cdb4c64e29b59f1c5a6ae4906f6001e31661b50e2  block_92.blp
9227c4f5032419d710f5b3bfbefd3bdd333e04b216df049d7ba9406b9ee7f17c  block_107.blp
SUMAS
# --- objetos y recursos (una vez, sobre la normal; la prueba debe tener los mismos w3u e imp) ---
for f in war3map.w3u war3map.imp; do
  $W extract TerrainDev-Titulo-v23b.w3x $f -o $P/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v23b-prueba.w3x $f -o $P/p-$f > /dev/null && cmp -s $P/$f $P/p-$f || { echo "prueba: $f distinto"; exit 1; }
done
mkdir -p $P/obj
python3 -I scripts/enemigos_v23c.py modelos/enemigos-base-v23c $BL $T/classic-assets/Units $P/war3map.w3u \
  $P/obj/war3map.w3u $P/war3map.imp $P/obj/war3map.imp $P/rec > $P/enemigos.txt || exit 1
python3 -I scripts/enemigos_v23c.py modelos/enemigos-base-v23c $BL $T/classic-assets/Units $P/war3map.w3u \
  $P/obj/w2 $P/war3map.imp $P/obj/i2 $P/rec2 > /dev/null || exit 1
cmp -s $P/obj/war3map.w3u $P/obj/w2 && cmp -s $P/obj/war3map.imp $P/obj/i2 || { echo "los objetos no salen iguales dos veces"; exit 1; }
mkdir -p v23c; cp $P/rec/tamanos.json v23c/tamanos-v23c.json
: > $P/lista.tsv
for f in war3map.w3u war3map.imp; do printf '%s\t%s\n' $f $P/obj/$f >> $P/lista.tsv; done
while IFS=$'\t' read -r n f; do
  $W extract TerrainDev-Titulo-v23b.w3x "$n" -o $P/existe > /dev/null 2>&1 && { echo "ya existe en la base: $n"; exit 1; }
  printf '%s\t%s\n' "$n" "$P/rec/$f" >> $P/lista.tsv
done < $P/rec/imports.tsv
for par in "v23b f589c71d96996f71d0cd15dd56dfb6ff6486774dbebd4d447b7dd652d348ddde v23c normal" \
           "v23b-prueba 93e7b401ae8ef16c5f3433b668943330cf8600858b36b7d80815fd5c4295b961 v23c-prueba prueba"; do
  set -- $par; v=$1; H=$2; N=$3; m=$4
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v23c.py $v/war3map.j $N/war3map.j $P/rec/tamanos.json $a || exit 1
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción distinta de $n"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O > $P/$N-diff.txt
  D=$(sed -n '/^payloads that differ/,/^$/p' $P/$N-diff.txt | tail -n +2 | awk 'NF{print $1}' | sort | tr '\n' ' ')
  echo "$N: difieren $D; añadidos $(( $(wc -l < $P/lista.tsv) - 2 ))"
  X=$(echo "$D" | tr ' ' '\n' | grep -vxE '\(attributes\)|\(listfile\)|war3map\.(j|w3u|imp)|')
  [ -z "$X" ] || { echo "$N: cambió algo más: $X"; cat $P/$N-diff.txt; exit 1; }
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
cat $P/enemigos.txt
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v23c v23c-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
