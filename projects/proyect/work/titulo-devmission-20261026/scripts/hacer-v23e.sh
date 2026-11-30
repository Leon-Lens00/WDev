#!/bin/bash
# v23e (23/11/2026), tras jugar v23d: El Caníbal en la ronda 1 y el Peruano Obrero en la 2; retratos de los modelos
# copiados (antes negros); Matias y Maxmaso sin brillo de héroe; presentación del jefe encuadrada sólo con lo visible;
# icono de la barra de vida del jefe (HealthJefe2..A) con el jefe nuevo.
# Objetos: enemigos_v23e.py sobre los de v23b (como v23c); recursos del jefe: jefe_pres_v23e.py; j: v23e.py.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PY=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v23e-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/mdl $P/ico
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
for d in enemigos-base-v23c leon-v23c retratos-v23e; do (cd modelos/$d && sha256sum -c --quiet SHA256SUMS) || exit 1; done
BL=$S/pattack/ext/_unnamed
(cd $BL && sha256sum -c --quiet) <<'SUMAS' || { echo "texturas de pattack distintas"; exit 1; }
c899cfd517c2b09c230d60914d63d88f5b04fe2bceaf8b1daeb611c1159f0188  block_40.blp
f6b5683516d561ed243be2390b4f9367c7051daa0855a07c4ef043fcf52c71d3  block_68.blp
cafcacbd2866d21119b2ac9e8675b7304ae9dcdce7bcaf204dea5a413bcc59d3  block_69.blp
a17149bb728e3a56bb85196cdb4c64e29b59f1c5a6ae4906f6001e31661b50e2  block_92.blp
9227c4f5032419d710f5b3bfbefd3bdd333e04b216df049d7ba9406b9ee7f17c  block_107.blp
SUMAS
echo "f589c71d96996f71d0cd15dd56dfb6ff6486774dbebd4d447b7dd652d348ddde  TerrainDev-Titulo-v23b.w3x" | sha256sum -c --quiet || exit 1
# --- objetos sobre v23b (la prueba debe tener los mismos w3u e imp) ---
for f in war3map.w3u war3map.imp; do
  $W extract TerrainDev-Titulo-v23b.w3x $f -o $P/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v23b-prueba.w3x $f -o $P/p-$f > /dev/null && cmp -s $P/$f $P/p-$f || { echo "prueba: $f distinto"; exit 1; }
  $W extract TerrainDev-Titulo-v23d.w3x $f -o $P/d-$f > /dev/null || exit 1
done
mkdir -p $P/obj
python3 -I scripts/enemigos_v23e.py modelos/enemigos-base-v23c $BL $T/classic-assets/Units $P/war3map.w3u \
  $P/obj/war3map.w3u $P/war3map.imp $P/obj/war3map.imp $P/rec > $P/enemigos.txt || exit 1
python3 -I scripts/enemigos_v23e.py modelos/enemigos-base-v23c $BL $T/classic-assets/Units $P/war3map.w3u \
  $P/obj/w2 $P/war3map.imp $P/obj/i2 $P/rec2 > /dev/null || exit 1
cmp -s $P/obj/war3map.w3u $P/obj/w2 && cmp -s $P/obj/war3map.imp $P/obj/i2 || { echo "los objetos no salen iguales dos veces"; exit 1; }
(cd $P/rec && sha256sum *) > $P/r1.sum; (cd $P/rec2 && sha256sum *) > $P/r2.sum
cmp -s $P/r1.sum $P/r2.sum || { echo "los recursos de enemigos no salen iguales dos veces"; exit 1; }
# frente a v23d sólo cambian los cinco objetos de las rondas 1 y 2
python3 -I - $P/d-war3map.w3u $P/obj/war3map.w3u <<'PYEOF' || exit 1
import sys
sys.path.insert(0, 'scripts')
from pathlib import Path
from w3b_titulo import parse
a, b = (parse(Path(p).read_bytes())[1] for p in sys.argv[1:3])
fa = {(r[1] if r[1].strip(b"\0") else r[0]): r for t in a for r in t}
fb = {(r[1] if r[1].strip(b"\0") else r[0]): r for t in b for r in t}
assert fa.keys() == fb.keys()
cambia = sorted(k.decode() for k in fa if sorted(fa[k][2]) != sorted(fb[k][2]))
assert cambia == ['ne00', 'ne01', 'nj02', 'nlpr', 'nmcf'], cambia
print('objetos cambiados frente a v23d:', *cambia)
PYEOF
mkdir -p v23e; cp $P/rec/tamanos.json v23e/tamanos-v23e.json
# --- recursos del jefe ---
for m in ChaosWarlock Necromancer SpiderBlack MountainGiant; do cp modelos/enemigos-base-v23c/$m.mdx $P/mdl/; done
for m in PeruanoObrero PeruanoTanque PeruanaSidosa Matias Maxmaso; do cp $P/rec/$m.mdx $P/mdl/; done
for c in 2 3 4 5 6 7 8 9 A; do for f in JefeIcono HealthJefe; do
  $W extract TerrainDev-Titulo-v23d.w3x "UI\\HealthBarsHorizontal\\$f$c.mdx" -o $P/ico/$f$c.mdx > /dev/null || exit 1
done; done
$PY -I scripts/jefe_pres_v23e.py $P/mdl $P/ico $P/out > $P/medidas.txt || exit 1
$PY -I scripts/jefe_pres_v23e.py $P/mdl $P/ico $P/out2 > /dev/null || exit 1
(cd $P/out && sha256sum *.mdx *.blp medidas.json) > $P/a.sum; (cd $P/out2 && sha256sum *.mdx *.blp medidas.json) > $P/b.sum
cmp -s $P/a.sum $P/b.sum || { echo "los recursos del jefe no salen iguales dos veces"; exit 1; }
[ $(wc -l < $P/a.sum) = 37 ] || { echo "faltan recursos del jefe"; exit 1; }
cp $P/out/medidas.json v23e/medidas-jefes-v23e.json
# --- lista de miembros ---
: > $P/lista.tsv
for f in war3map.w3u war3map.imp; do printf '%s\t%s\n' $f $P/obj/$f >> $P/lista.tsv; done
while IFS=$'\t' read -r n f; do printf '%s\t%s\n' "$n" "$P/rec/$f" >> $P/lista.tsv; done < $P/rec/imports.tsv
for r in 2 3 4 5 6 7 8 9 10; do
  printf '%s\t%s\n' "war3mapImported\\PresJefe$r.mdx" $P/out/PresJefe$r.mdx >> $P/lista.tsv
  printf '%s\t%s\n' "war3mapImported\\JefeNombre$r.blp" $P/out/JefeNombre$r.blp >> $P/lista.tsv
done
for c in 2 3 4 5 6 7 8 9 A; do for f in JefeIcono HealthJefe; do
  printf '%s\t%s\n' "UI\\HealthBarsHorizontal\\$f$c.mdx" $P/out/$f$c.mdx >> $P/lista.tsv
done; done
for par in "v23d 79bc857ec72e5294567003d29c9da117ed88f46add74daeb28bb3903702e3e11 v23e normal" \
           "v23d-prueba 6e67366c61f62f5ff06ea39808a6c800f3a2c392a862a83686e60cb63da02192 v23e-prueba prueba"; do
  set -- $par; v=$1; H=$2; N=$3; m=$4
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v23e.py $v/war3map.j $N/war3map.j $P/rec/tamanos.json $P/out/medidas.json $a || exit 1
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
  cut -f1 $P/lista.tsv | sort > $P/permitidos.txt; printf '%s\n' '(attributes)' '(listfile)' war3map.j >> $P/permitidos.txt
  D=$(sed -n '/^payloads that differ/,/^$/p' $P/$N-diff.txt | tail -n +2 | awk 'NF{print $1}')
  X=$(echo "$D" | grep -vxFf $P/permitidos.txt | grep .)
  [ -z "$X" ] || { echo "$N: cambió algo más: $X"; exit 1; }
  NUEVOS=$(sed -n '/^only in B/,/^$/p' $P/$N-diff.txt | tail -n +2 | awk 'NF{print $1}' | sort | tr '\n' ' ')
  [ "$NUEVOS" = 'war3mapImported\Matias_Portrait.mdx war3mapImported\PeruanaSidosa_Portrait.mdx war3mapImported\PeruanoObrero_Portrait.mdx war3mapImported\PeruanoTanque_Portrait.mdx ' ] || { echo "$N: nuevos inesperados: $NUEVOS"; exit 1; }
  sed -n '/^only in A/,/^$/p' $P/$N-diff.txt | grep -q . && { echo "$N: se perdió algo"; exit 1; }
  echo "$N: difieren $(echo "$D" | grep -c .): $(echo $D | tr ' ' '\n' | sed 's/.*\\//' | tr '\n' ' ')"
  echo "$N: nuevos $NUEVOS"
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
cat $P/medidas.txt; tail -n +2 $P/enemigos.txt | head -6
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v23e v23e-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
