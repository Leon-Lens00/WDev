#!/bin/bash
# v23d (23/11/2026): presentación del jefe, icono de su barra y nombre para los enemigos de pattack (v23c).
# Recursos: scripts/jefe_pres_v23d.py (dos veces, deben salir iguales); j: scripts/v23d.py (JefePres_Medidas).
# Entradas: modelos/enemigos-base-v23c y modelos/leon-v23c (SHA256SUMS); PeruanoTanque y PeruanaSidosa retexturados y
# JefeIcono2..A salen del propio v23c. Sólo se reemplazan miembros que ya existen en la base.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PY=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
P=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad/v23d-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/mdl $P/ico
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
(cd modelos/enemigos-base-v23c && sha256sum -c --quiet SHA256SUMS) || exit 1
(cd modelos/leon-v23c && sha256sum -c --quiet SHA256SUMS) || exit 1
B=TerrainDev-Titulo-v23c.w3x
echo "b3c7c5e28cb6058eb0299c9be752ba5c593018b6fbecaa96dbf557bcdf8f5f3c  $B" | sha256sum -c --quiet || exit 1
# --- entradas ---
for m in Ghoul ChaosWarlock Necromancer SpiderBlack MountainGiant; do cp modelos/enemigos-base-v23c/$m.mdx $P/mdl/; done
for m in Matias Maxmaso; do cp modelos/leon-v23c/$m.mdx $P/mdl/; done
for m in PeruanoTanque PeruanaSidosa; do
  $W extract $B "war3mapImported\\$m.mdx" -o $P/mdl/$m.mdx > /dev/null || exit 1
done
for c in 2 3 4 5 6 7 8 9 A; do
  $W extract $B "UI\\HealthBarsHorizontal\\JefeIcono$c.mdx" -o $P/ico/JefeIcono$c.mdx > /dev/null || exit 1
done
# --- recursos ---
$PY -I scripts/jefe_pres_v23d.py $P/mdl $P/ico $P/out > $P/medidas.txt || exit 1
$PY -I scripts/jefe_pres_v23d.py $P/mdl $P/ico $P/out2 > /dev/null || exit 1
(cd $P/out && sha256sum *.mdx *.blp medidas.json) > $P/a.sum; (cd $P/out2 && sha256sum *.mdx *.blp medidas.json) > $P/b.sum
cmp -s $P/a.sum $P/b.sum || { echo "los recursos no salen iguales dos veces"; exit 1; }
[ $(wc -l < $P/a.sum) = 28 ] || { echo "faltan recursos"; exit 1; }
mkdir -p v23d; cp $P/out/medidas.json v23d/medidas-jefes-v23d.json
: > $P/lista.tsv
for r in 2 3 4 5 6 7 8 9 10; do
  printf '%s\t%s\n' "war3mapImported\\PresJefe$r.mdx" $P/out/PresJefe$r.mdx >> $P/lista.tsv
  printf '%s\t%s\n' "war3mapImported\\JefeNombre$r.blp" $P/out/JefeNombre$r.blp >> $P/lista.tsv
done
for c in 2 3 4 5 6 7 8 9 A; do
  printf '%s\t%s\n' "UI\\HealthBarsHorizontal\\JefeIcono$c.mdx" $P/out/JefeIcono$c.mdx >> $P/lista.tsv
done
for par in "v23c b3c7c5e28cb6058eb0299c9be752ba5c593018b6fbecaa96dbf557bcdf8f5f3c v23d normal" \
           "v23c-prueba bfd91b5df0ffca26ccd5894b6f5f67d1f117232fc10596ff1df8b38b24bea63b v23d-prueba prueba"; do
  set -- $par; v=$1; H=$2; N=$3; m=$4
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v23d.py $v/war3map.j $N/war3map.j $P/out/medidas.json $a || exit 1
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  while IFS=$'\t' read -r n f; do
    $W extract $B "$n" -o $P/viejo > /dev/null 2>&1 || { echo "no está en la base: $n"; exit 1; }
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
  echo "$N: difieren $(echo $D | wc -w) miembros; reemplazados $(wc -l < $P/lista.tsv) + j"
  X=$(echo "$D" | tr ' ' '\n' | grep -vxE '\(attributes\)|\(listfile\)|war3map\.j|war3mapImported\\(PresJefe([2-9]|10)\.mdx|JefeNombre([2-9]|10)\.blp)|UI\\HealthBarsHorizontal\\JefeIcono[2-9A]\.mdx|')
  [ -z "$X" ] || { echo "$N: cambió algo más: $X"; cat $P/$N-diff.txt; exit 1; }
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
cat $P/medidas.txt
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v23d v23d-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
