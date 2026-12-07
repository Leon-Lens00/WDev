#!/bin/bash
# v27y (30/11/2026), sobre v27x: W del Fénix como Fire Spirits de DotA (4 espíritus en órbita que se lanzan al punto) y
# recargas como los demás personajes (v27y.py, objetos_v27y.py). Sin imports nuevos. Seis variantes; LAN, 4j, 2j y 4jb.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v27y-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
66430935dbf0025740f78248ef5860d0c5d621946a2158d80800e3e4f27b5b62  TerrainDev-Titulo-v27x.w3x
1c095e5f1d0b9f3a0e023fb9999250a674c3993f5b736eb90dbab31c24970fb2  TerrainDev-Titulo-v27x-intro-original.w3x
81965960b42030f20de86bfc25703b646ee742300dd11ca73745ba453ecd9433  TerrainDev-Titulo-v27x-prueba.w3x
3cb80cd7c1674941901f334c7bad4520d50a1b1ed1705d8d32758ffb85cf91f5  TerrainDev-Titulo-v27x-lan.w3x
369e664880c010da276a8f90fc5c5f9711e1054ac53603c94d4a6940edddd3f7  TerrainDev-Titulo-v27x-jugadores.w3x
165c3b0bb7a68edd652f8e0231badbc1ac790b0f359a354a1efd07fcf579ce57  TerrainDev-Titulo-v27x-jugadores-registro.w3x
SUMS
# Objetos: iguales en las seis bases; se hacen una vez.
for f in war3map.w3u war3map.w3a; do
  $W extract TerrainDev-Titulo-v27x.w3x "$f" -o $P/$f > /dev/null || exit 1
  for v in v27x-intro-original v27x-prueba v27x-lan v27x-jugadores v27x-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v27y.py $P/war3map.w3u $P/war3map.w3a $P/w3u $P/w3a || exit 1
python3 -I scripts/objetos_v27y.py $P/war3map.w3u $P/war3map.w3a $P/w3u2 $P/w3a2 > /dev/null || exit 1
for f in w3u w3a; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a >> $P/lista.tsv
for par in "v27x v27y" "v27x-intro-original v27y-intro-original" "v27x-prueba v27y-prueba" "v27x-lan v27y-lan" \
           "v27x-jugadores v27y-jugadores" "v27x-jugadores-registro v27y-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27y.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27y.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.w3u','war3map.w3a'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27y-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27y-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27y-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27y-lan/map.cfg
mkdir -p $P/jrx v27y-4j; $W mpq extract-all TerrainDev-Titulo-v27y-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27y-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27y-4j/map.cfg
[ "$(diff $P/4j.cfg v27y-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27y-4j/map.cfg
mkdir -p v27y-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27y-2j/map.cfg
[ "$(diff $P/4j.cfg v27y-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v27y-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27y-4jb/map.cfg
[ "$(diff $P/4j.cfg v27y-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27y v27y-intro-original v27y-prueba v27y-jugadores v27y-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
