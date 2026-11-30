#!/bin/bash
# v24f (25/11/2026), sobre v24e: escenario circular al pasar el cursor, voces fuera, música +25 %, sonidos D.O.N por
# distancia y botín de élite (v24f.py, objetos_v24f.py, texturas_v24f.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PYP=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v24f-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/in
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
5d339433724d89c3291247f0e0aaa518c6a8ef52ee7cf1770a33bcddbb68aff2  TerrainDev-Titulo-v24e.w3x
a9a9dc9c6245d8167ed2b23350113e3bb9b498a3fb2fc7b3a3ef28bef58b4418  TerrainDev-Titulo-v24e-intro-original.w3x
SUMS
$PYP -I scripts/texturas_v24f.py fuentes/btn-v24f texturas-v24f > /dev/null || exit 1
for f in war3map.w3b war3map.w3u; do
  $W extract TerrainDev-Titulo-v24e.w3x $f -o $P/in/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v24e-intro-original.w3x $f -o $P/io > /dev/null && cmp -s $P/in/$f $P/io || { echo "$f distinto entre las bases"; exit 1; }
done
python3 -I scripts/objetos_v24f.py $P/in $P/obj || exit 1
python3 -I scripts/objetos_v24f.py $P/in $P/obj2 > /dev/null && cmp -s $P/obj/war3map.w3b $P/obj2/war3map.w3b && cmp -s $P/obj/war3map.w3u $P/obj2/war3map.w3u || { echo "objetos distintos en dos pasadas"; exit 1; }
for par in "v24f v24e" "v24f-intro-original v24e-intro-original"; do
  set -- $par; N=$1; Bv=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v24f.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v24f.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  for par2 in "war3map.j:$N/war3map.j" "war3map.w3b:$P/obj/war3map.w3b" "war3map.w3u:$P/obj/war3map.w3u" \
              "war3mapImported\\EscCirculo0.blp:texturas-v24f/EscCirculo0.blp" "war3mapImported\\EscCirculo1.blp:texturas-v24f/EscCirculo1.blp" \
              "war3mapImported\\EscCirculo2.blp:texturas-v24f/EscCirculo2.blp"; do
    n=${par2%%:*}; f=${par2#*:}
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  for par2 in "war3map.j:$N/war3map.j" "war3map.w3b:$P/obj/war3map.w3b" "war3map.w3u:$P/obj/war3map.w3u" \
              "war3mapImported\\EscCirculo0.blp:texturas-v24f/EscCirculo0.blp" "war3mapImported\\EscCirculo1.blp:texturas-v24f/EscCirculo1.blp" \
              "war3mapImported\\EscCirculo2.blp:texturas-v24f/EscCirculo2.blp"; do
    n=${par2%%:*}; f=${par2#*:}
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción de $n distinta"; exit 1; }
  done
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.w3b', 'war3map.w3u'}, difieren
assert d['OnlyInA'] == [] and sorted(d['OnlyInB']) == ['war3mapImported\\EscCirculo%d.blp' % i for i in range(3)], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), *difieren, '; nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v24f v24f-intro-original; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
