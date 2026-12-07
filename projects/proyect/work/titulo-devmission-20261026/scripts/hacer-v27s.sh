#!/bin/bash
# v27s (30/11/2026), sobre v27r: sin BonusMod ni mejoras; vida y daño fijos por tipo, jefes +35 % por jugador con
# 'Rdjv', jefe propio en la wave 1 y héroes a 150 (v27s.py, objetos_v27s.py). Cambian j, w3u y w3q. Seis variantes.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27s-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
34196b093101c3aeac6f8f015a8d7b821e24e06c02b06b7fe23f4b9fef455783  TerrainDev-Titulo-v27r-intro-original.w3x
ad961070d14484631d6641ba2644ab2e8de5910265719ac78b8d6b5214b0e6fe  TerrainDev-Titulo-v27r-jugadores-registro.w3x
d1572a847f5deaa7411f8082f635c20f90bd2052cecd64ff2ed40857cc9eca50  TerrainDev-Titulo-v27r-jugadores.w3x
1cae659ca67cb890fb1d80b90f96b43c501897cc60bdc5b98d2473917ba3ee1a  TerrainDev-Titulo-v27r-lan.w3x
e90b6bd6b8059695c73761666e913d637c7d86970e0a1fbd7655d42132462c63  TerrainDev-Titulo-v27r-prueba.w3x
4c4e0a5b2d6f8182c05f676c55bc057be2fde76338a0d516a56f4d935ea2580e  TerrainDev-Titulo-v27r.w3x
SUMS
# Objetos: iguales en las seis bases; se hacen una vez.
for f in war3map.w3u war3map.w3q; do
  $W extract TerrainDev-Titulo-v27r.w3x "$f" -o $P/$f > /dev/null || exit 1
  for v in v27r-intro-original v27r-prueba v27r-lan v27r-jugadores v27r-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v27s.py $P/war3map.w3u $P/w3u $P/war3map.w3q $P/w3q || exit 1
python3 -I scripts/objetos_v27s.py $P/war3map.w3u $P/w3u2 $P/war3map.w3q $P/w3q2 > /dev/null || exit 1
for f in w3u w3q; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u >> $P/lista.tsv
printf '%s\t%s\n' war3map.w3q $P/w3q >> $P/lista.tsv
for par in "v27r v27s" "v27r-intro-original v27s-intro-original" "v27r-prueba v27s-prueba" "v27r-lan v27s-lan" \
           "v27r-jugadores v27s-jugadores" "v27r-jugadores-registro v27s-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27s.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27s.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.w3u','war3map.w3q'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u y w3q')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27s-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27s-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27s-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27s-lan/map.cfg
mkdir -p $P/jrx v27s-4j; $W mpq extract-all TerrainDev-Titulo-v27s-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27s-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27s-4j/map.cfg
[ "$(diff $P/4j.cfg v27s-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27s-4j/map.cfg
# v27s: LAN de 2 con amarillo (hueco 5) y rosa (hueco 8), los demás cerrados.
mkdir -p v27s-2j
sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27s-2j/map.cfg
[ "$(diff $P/4j.cfg v27s-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
# LAN de 4 con rojo (1), morado (4), amarillo (5) y rosa (8).
mkdir -p v27s-4jb
sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27s-4jb/map.cfg
[ "$(diff $P/4j.cfg v27s-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27s v27s-intro-original v27s-prueba v27s-jugadores v27s-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
