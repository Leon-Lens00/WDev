#!/bin/bash
# v28y (01/12/2026), sobre v28x: Soldado con Granadas (humo, fragmentación o morteros del Machinegunner) y Apoyo por
# radio, y la R con 4 aviones (v28y.py); descripción de ASq4 y cartas DS46-DS47 (objetos_v28y.py); cohete, estela y
# humo de Toys (fuentes/v28y, modelos_v28y.py) y sus sonidos a WAV 22050 mono.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28y-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
05cbc38ebd25fe766f87f5b8fc09191e8e4b586fd5f19a330062b587f0066960  TerrainDev-Titulo-v28x.w3x
f7052102604c0649288afbfd885959882c504406626f59dcd34a957b3b6c5f0a  TerrainDev-Titulo-v28x-intro-original.w3x
02cec97f2a17ab6814947e1acea5b2aeee290fd538f52669dd659b8635e95406  TerrainDev-Titulo-v28x-prueba.w3x
b15bb8105e7dcd6088a8d3960fa9de61837032dec46a15890df68b6c97dec6e1  TerrainDev-Titulo-v28x-lan.w3x
87843f60ca2278dd2728dc16a2f1eabc8e9fc078425a15e322a0f1260475272a  TerrainDev-Titulo-v28x-jugadores.w3x
5f7518a57a11c1cee3b067f0cae1be943e9490bf37e36c43910804f2ad529d17  TerrainDev-Titulo-v28x-jugadores-registro.w3x
SUMS
(cd fuentes/v28y && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v28y distintas"; exit 1; }
for f in war3map.w3a war3map.w3b war3map.imp; do
  $W extract TerrainDev-Titulo-v28x.w3x "$f" -o $P/base/$f > /dev/null || exit 1
  for v in v28x-intro-original v28x-prueba v28x-lan v28x-jugadores v28x-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
B0=$P/base
python3 -I scripts/objetos_v28y.py $B0/war3map.w3a $B0/war3map.w3b $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v28y.py $B0/war3map.w3a $B0/war3map.w3b $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
SON="smoke:SldHumo explosion_blast:SldMortero"
for d in r1 r2; do
  python3 -I scripts/modelos_v28y.py fuentes/v28y $P/$d > $P/$d.log || exit 1
  for par in $SON; do
    o=${par%%:*}; n=${par##*:}
    ffmpeg -v error -y -i fuentes/v28y/$o.mp3 -ac 1 -ar 22050 -c:a pcm_s16le -bitexact -map_metadata -1 -fflags +bitexact $P/$d/$n.wav || exit 1
  done
done
cat $P/r1.log
NUEVOS="SldMortero.mdx SldEstela.mdx SldHumo.mdx SldHumo.wav SldMortero.wav"
for f in $NUEVOS; do cmp -s $P/r1/$f $P/r2/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
cp fuentes/v28y/BTNgrenade.blp $P/r1/
NUEVOS="$NUEVOS BTNgrenade.blp"
export NUEVOS
python3 -I - $B0/war3map.imp $P/imp $P/nuevos.txt <<'PYEOF' || exit 1
import os, struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = ['war3mapImported\\' + f for f in os.environ['NUEVOS'].split()]
open(sys.argv[3], 'w').write('\n'.join(nuevos) + '\n')
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
PYEOF
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3a $P/w3a war3map.w3b $P/w3b war3map.imp $P/imp >> $P/lista.tsv
for f in $NUEVOS; do printf '%s\t%s\n' "war3mapImported\\$f" $P/r1/$f >> $P/lista.tsv; done
[ "$(wc -l < $P/lista.tsv)" = "$((3 + $(wc -l < $P/nuevos.txt)))" ] || { echo "lista e imp no cuadran"; exit 1; }
for par in "v28x v28y" "v28x-intro-original v28y-intro-original" "v28x-prueba v28y-prueba" "v28x-lan v28y-lan" \
           "v28x-jugadores v28y-jugadores" "v28x-jugadores-registro v28y-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28y.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28y.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción distinta de $n"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
nuevos=set(open('$P/nuevos.txt').read().split())
assert dif=={'war3map.j','war3map.w3a','war3map.w3b','war3map.imp'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3a, w3b, imp;', len(nuevos), 'nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28y-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28y-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28y-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28y-lan/map.cfg
mkdir -p $P/jrx v28y-4j; $W mpq extract-all TerrainDev-Titulo-v28y-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28y-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28y-4j/map.cfg
[ "$(diff $P/4j.cfg v28y-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28y-4j/map.cfg
mkdir -p v28y-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28y-2j/map.cfg
[ "$(diff $P/4j.cfg v28y-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28y-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28y-4jb/map.cfg
[ "$(diff $P/4j.cfg v28y-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28y v28y-intro-original v28y-prueba v28y-jugadores v28y-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
