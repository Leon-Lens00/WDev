#!/bin/bash
# v27k (29/11/2026), sobre v27j: E Fénix de Ivan (v27k.py; AIq5 y carta DL0K en objetos_v27k.py). Cambian j, w3a y w3b.
# Seis variantes; LAN y 4 rehacen map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27k-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
b088865bbfa8a4c971954e9b13d01763be5b3a0efbd38a693f99309288dba2f2  TerrainDev-Titulo-v27j-intro-original.w3x
78527e3ec16de233c8dbb8dab3337e5c29030afc7f5fede8fd082749522fc8e0  TerrainDev-Titulo-v27j-jugadores-registro.w3x
86e08c5013069fe717ef2e3dc8b9615b209d5bd60731e54a74de58d466594026  TerrainDev-Titulo-v27j-jugadores.w3x
ad8ee78fd1b08bfa91bfd63b280d3c7a4d64da8e367f1a3dbd9fcb1085ead9db  TerrainDev-Titulo-v27j-lan.w3x
7530f0229376cedc5a5cf2aa9c0e6de1b0ecccf06a5e607f72186f2c8f1edb84  TerrainDev-Titulo-v27j-prueba.w3x
47bb74332133aca0a29a74024f66f6af329d4a83f0fb4f387800062dbd000727  TerrainDev-Titulo-v27j.w3x
SUMS
# Objetos: iguales en las seis bases; se hacen una vez.
for f in war3map.w3a war3map.w3b; do
  $W extract TerrainDev-Titulo-v27j.w3x "$f" -o $P/$f > /dev/null || exit 1
  for v in v27j-intro-original v27j-prueba v27j-lan v27j-jugadores v27j-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v27k.py $P/war3map.w3a $P/war3map.w3b $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v27k.py $P/war3map.w3a $P/war3map.w3b $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3a $P/w3a >> $P/lista.tsv
printf '%s\t%s\n' war3map.w3b $P/w3b >> $P/lista.tsv
for par in "v27j v27k" "v27j-intro-original v27k-intro-original" "v27j-prueba v27k-prueba" "v27j-lan v27k-lan" \
           "v27j-jugadores v27k-jugadores" "v27j-jugadores-registro v27k-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27k.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27k.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.w3a','war3map.w3b'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3a, w3b')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27k-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27k-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27k-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27k-lan/map.cfg
mkdir -p $P/jrx v27k-4j; $W mpq extract-all TerrainDev-Titulo-v27k-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27k-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27k-4j/map.cfg
[ "$(diff $P/4j.cfg v27k-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27k-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27k v27k-intro-original v27k-prueba v27k-jugadores v27k-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
