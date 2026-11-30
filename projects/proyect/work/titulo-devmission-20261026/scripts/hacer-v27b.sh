#!/bin/bash
# v27b (28/11/2026), sobre v27a: jefes +169 por tanda, comunes a media vida y más daño de armas (v27b.py). Sólo el j. Seis variantes; la LAN y la de 4 rehacen su map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27b-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
226eb2efbef91b7dc7d7a9b3f87d2598abe0029b1a30f5fe2314e5eb4f8d0edb  TerrainDev-Titulo-v27a.w3x
69585485e17cc2d1f36d9a84439418f571b5171c328dab55d4bf607deeb0c0ae  TerrainDev-Titulo-v27a-intro-original.w3x
eec9e9ef98033fa8025dcedb85c30d55cdef473af9e241d678676c0023fdf4a3  TerrainDev-Titulo-v27a-prueba.w3x
3abb613e6234d66eb53a7a70acc85411e492c633ad5c98a7c283a96b8db67e8f  TerrainDev-Titulo-v27a-lan.w3x
3cae076ed962070847e45925cd0c2ead5630cd2b1cb6939ff09fc563a07bf1f8  TerrainDev-Titulo-v27a-jugadores.w3x
8233f9b137de0de9c2f862ad821d72c6ceb5ca49591311cc734f75be9c0a127b  TerrainDev-Titulo-v27a-jugadores-registro.w3x
SUMS
for par in "v27a v27b -" "v27a-intro-original v27b-intro-original -" "v27a-prueba v27b-prueba -" "v27a-lan v27b-lan -" \
           "v27a-jugadores v27b-jugadores -" "v27a-jugadores-registro v27b-jugadores-registro -"; do
  set -- $par; Bv=$1; N=$2; OP=$3; [ "$OP" = - ] && OP=
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27b.py $Bv/war3map.j $N/war3map.j $OP > /dev/null || exit 1
  python3 -I scripts/v27b.py $Bv/war3map.j $P/dos.j $OP > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB']);print('difiere sólo war3map.j')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27b-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27b-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27b-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27b-lan/map.cfg
mkdir -p $P/jrx v27b-4j; $W mpq extract-all TerrainDev-Titulo-v27b-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27b-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27b-4j/map.cfg
[ "$(diff $P/4j.cfg v27b-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27b-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27b v27b-intro-original v27b-prueba v27b-jugadores v27b-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
