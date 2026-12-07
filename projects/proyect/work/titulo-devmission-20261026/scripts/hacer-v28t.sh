#!/bin/bash
# v28t (30/11/2026), sobre v28s: efectos del Invoker como en DotA (v28t.py); piezas hIk1, hIk2, hIk4-hIk6 (objetos_v28t.py).
# Sólo cambian war3map.j y war3map.w3u.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28t-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
f453c37cfc223bbe924fd3aaf856c42a20ba7085f967042e1f6c41a0297399d2  TerrainDev-Titulo-v28s.w3x
d0cbf7ae68c57407435cb1b7b3f550148039a93d34e7c920d20006832ecee638  TerrainDev-Titulo-v28s-intro-original.w3x
3880c95a6a3130712a8d1acfa0f8ba7a86b94d2fb401c46c42f19429f1f74b69  TerrainDev-Titulo-v28s-prueba.w3x
6bdd8077440c1373664f6ddb80e1925ff730fa1bf3150b7720099ffbb345ee52  TerrainDev-Titulo-v28s-lan.w3x
1e3a646255c82419db9b0af3ffb8533808b672695c08b6156ddb68c225c7daa6  TerrainDev-Titulo-v28s-jugadores.w3x
e4ceb18ea312200eb27378bc992c7182038592c62304975d1b7cb564d6e457e8  TerrainDev-Titulo-v28s-jugadores-registro.w3x
SUMS
$W extract TerrainDev-Titulo-v28s.w3x war3map.w3u -o $P/w3u0 > /dev/null || exit 1
for v in v28s-intro-original v28s-prueba v28s-lan v28s-jugadores v28s-jugadores-registro; do
  $W extract TerrainDev-Titulo-$v.w3x war3map.w3u -o $P/otro > /dev/null && cmp -s $P/otro $P/w3u0 || { echo "$v: w3u distinto"; exit 1; }
done
python3 -I scripts/objetos_v28t.py $P/w3u0 $P/w3u || exit 1
python3 -I scripts/objetos_v28t.py $P/w3u0 $P/w3u2 > /dev/null && cmp -s $P/w3u $P/w3u2 || { echo "w3u distinto en dos pasadas"; exit 1; }
for par in "v28s v28t" "v28s-intro-original v28t-intro-original" "v28s-prueba v28t-prueba" "v28s-lan v28t-lan" \
           "v28s-jugadores v28t-jugadores" "v28s-jugadores-registro v28t-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28t.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28t.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  $W mpq add $P/c0.w3x war3map.w3u --file $P/w3u -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W extract $O war3map.w3u -o $P/re > /dev/null && cmp -s $P/re $P/w3u || { echo "$N: reextracción del w3u distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.w3u'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j y w3u')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28t-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28t-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28t-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28t-lan/map.cfg
mkdir -p $P/jrx v28t-4j; $W mpq extract-all TerrainDev-Titulo-v28t-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28t-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28t-4j/map.cfg
[ "$(diff $P/4j.cfg v28t-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28t-4j/map.cfg
mkdir -p v28t-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28t-2j/map.cfg
[ "$(diff $P/4j.cfg v28t-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28t-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28t-4jb/map.cfg
[ "$(diff $P/4j.cfg v28t-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28t v28t-intro-original v28t-prueba v28t-jugadores v28t-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
