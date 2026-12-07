#!/bin/bash
# v27t (30/11/2026), sobre v27s: sobrecarga 10 s y enfriado 5 s al tope (v27t.py); élites ×6 del común y jefes
# -35 % (objetos_v27t.py). Cambian j y w3u. Seis variantes.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27t-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
6ecf5165b49a996144590fcadfbc85b6b79c4f00f97e8f765c52f256a109016a  TerrainDev-Titulo-v27s-intro-original.w3x
f11c8deeaf7835c3b73851d7c4cc3974dc65dd1112d1a2d21ff7d9ef0cbca267  TerrainDev-Titulo-v27s-jugadores-registro.w3x
9422cff87886b425770ef281317afb3ce1d1af7ceb3fe4981f963e7f3f90666b  TerrainDev-Titulo-v27s-jugadores.w3x
be6721e92e43676fb4e57fa7680e4268bda4432f4c0396a77a4a80d8d4e8311a  TerrainDev-Titulo-v27s-lan.w3x
5b986fb6336957de304936cdac91f1c06405b268d9ef0979a823270b1950260e  TerrainDev-Titulo-v27s-prueba.w3x
fac62acb4a96a2cd1e2f6715df68f6e15101e7e47436f61fff9b653cefb8b638  TerrainDev-Titulo-v27s.w3x
SUMS
# Objetos: iguales en las seis bases; se hacen una vez.
for f in war3map.w3u; do
  $W extract TerrainDev-Titulo-v27s.w3x "$f" -o $P/$f > /dev/null || exit 1
  for v in v27s-intro-original v27s-prueba v27s-lan v27s-jugadores v27s-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v27t.py $P/war3map.w3u $P/w3u || exit 1
python3 -I scripts/objetos_v27t.py $P/war3map.w3u $P/w3u2 > /dev/null || exit 1
for f in w3u; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u >> $P/lista.tsv
for par in "v27s v27t" "v27s-intro-original v27t-intro-original" "v27s-prueba v27t-prueba" "v27s-lan v27t-lan" \
           "v27s-jugadores v27t-jugadores" "v27s-jugadores-registro v27t-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27t.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27t.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.w3u'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j y w3u')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27t-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27t-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27t-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27t-lan/map.cfg
mkdir -p $P/jrx v27t-4j; $W mpq extract-all TerrainDev-Titulo-v27t-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27t-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27t-4j/map.cfg
[ "$(diff $P/4j.cfg v27t-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27t-4j/map.cfg
# v27t: LAN de 2 con amarillo (hueco 5) y rosa (hueco 8), los demás cerrados.
mkdir -p v27t-2j
sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27t-2j/map.cfg
[ "$(diff $P/4j.cfg v27t-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
# LAN de 4 con rojo (1), morado (4), amarillo (5) y rosa (8).
mkdir -p v27t-4jb
sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27t-4jb/map.cfg
[ "$(diff $P/4j.cfg v27t-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27t v27t-intro-original v27t-prueba v27t-jugadores v27t-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
