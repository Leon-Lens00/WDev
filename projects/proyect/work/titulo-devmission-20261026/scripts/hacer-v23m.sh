#!/bin/bash
# v23m (24/11/2026), sobre v23k: lo mismo que v23l (no cargaba: textos del w3u con un cero de más), con
# objetos_v23l.py corregido y registros v23m. Contenido: voces más fuertes (peruchos_v23l.py), músicas niveladas (musica_v23l.py), j (v23l.py:
# volúmenes, a quién afecta cada mutación, élites al 20 % del jefe, bonos de vida sobre la base) y w3u (objetos_v23l.py:
# artillería para los de distancia, daño de élite). Sin imports nuevos: el imp no cambia.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PY=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v23m-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1 $P/mus
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
(cd fuentes/peruchos && sha256sum -c --quiet SHA256SUMS) || { echo "audios de los peruchos distintos"; exit 1; }
B0=TerrainDev-Titulo-v23k.w3x; B1=TerrainDev-Titulo-v23k-prueba.w3x
echo "082f3ecf4ef1e9ac493cffcbe28c3dd7ce8d0d100b8c00be12127c0edd87730e  $B0" | sha256sum -c --quiet || exit 1
echo "9dcd782fc45f4b9500350ea997847cffea61778c095ad4eadd8ec4a07f16a356  $B1" | sha256sum -c --quiet || exit 1
for n in war3map.w3u $(seq -f 'war3mapImported\OleadaTema%g.mp3' 1 10); do
  f=$(basename "${n//\\//}")
  $W extract $B0 "$n" -o $P/b0/$f > /dev/null || exit 1
  $W extract $B1 "$n" -o $P/b1/$f > /dev/null || exit 1
  cmp -s $P/b0/$f $P/b1/$f || { echo "$n distinto entre bases"; exit 1; }
done
cp $P/b0/OleadaTema*.mp3 $P/mus/
for d in a b; do
  $PY -I scripts/peruchos_v23l.py fuentes/peruchos $P/$d > $P/$d.log || exit 1
  $PY -I scripts/musica_v23l.py $P/mus $P/m$d > $P/m$d.log || exit 1
  python3 -I scripts/objetos_v23l.py $P/b0/war3map.w3u $P/w3u-$d $P/objetos-$d.json > $P/o$d.log || exit 1
  (cd $P/$d && sha256sum *.mp3 peruchos.json; cd $P/m$d && sha256sum *.mp3 musica.json; sha256sum $P/w3u-$d | cut -c1-64) > $P/$d.sum
done
cmp -s $P/a.sum $P/b.sum || { echo "audio u objetos distintos en dos pasadas"; exit 1; }
[ $(ls $P/a/*.mp3 | wc -l) = 45 ] && [ $(ls $P/ma/*.mp3 | wc -l) = 10 ] || { echo "faltan audios"; exit 1; }
cat $P/oa.log
mkdir -p v23m; cp $P/a/peruchos.json v23m/peruchos-v23m.json; cp $P/ma/musica.json v23m/musica-v23m.json
cp $P/objetos-a.json v23m/objetos-v23m.json; rm -rf v23m/voces; cp -r $P/a v23m/voces
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u-a >> $P/lista.tsv
for i in $(seq -w 1 45); do printf '%s\t%s\n' "war3mapImported\\PeruVoz$i.mp3" $P/a/PeruVoz$i.mp3 >> $P/lista.tsv; done
for i in $(seq 1 10); do printf '%s\t%s\n' "war3mapImported\\OleadaTema$i.mp3" $P/ma/OleadaTema$i.mp3 >> $P/lista.tsv; done
cut -f1 $P/lista.tsv > $P/cambian.txt; echo war3map.j >> $P/cambian.txt
for par in "v23k v23m normal" "v23k-prueba v23m-prueba prueba"; do
  set -- $par; v=$1; N=$2; m=$3
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v23m.py $v/war3map.j $N/war3map.j $a || exit 1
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
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json $P/cambian.txt <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
esperados = set(open(sys.argv[2]).read().split('\n')[:-1])
difieren = set(x['Name'] for x in d['Differences'])
assert difieren - {'(attributes)', '(listfile)'} == esperados, (difieren ^ esperados)
assert d['OnlyInA'] == [] and d['OnlyInB'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
tail -1 $P/a.log; cat $P/ma.log
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v23m v23m-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
