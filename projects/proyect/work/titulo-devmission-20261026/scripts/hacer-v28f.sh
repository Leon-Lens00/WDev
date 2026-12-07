#!/bin/bash
# v28f (30/11/2026), sobre v28e: W del Fénix acumula espíritus 5 s (v28f.py) y su texto (objetos_v28f.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28f-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
1f20037ef8336898e8872231be04a1550a7ff5af2ddfa2f5e505390457acdd7c  TerrainDev-Titulo-v28e.w3x
1cd28279516b47633f9fec200cd91ff374ca49b379e3ca0672e88e2539091504  TerrainDev-Titulo-v28e-intro-original.w3x
a01684ba5bf492d982ae015171e342fb9c90ccab5393491614c6d344c6c2dcce  TerrainDev-Titulo-v28e-prueba.w3x
8e2dcf6830dff18f7035dfdab194cbd76e3887f23b371892142e1d925ff47e88  TerrainDev-Titulo-v28e-lan.w3x
6539692265b868f26414a0aeae0eab8c7f64aa913925462b7483298c0f7ad550  TerrainDev-Titulo-v28e-jugadores.w3x
cf86083628f39b0154e29a810e563073ed43ec69f442db3ec44e00a8ef42a71b  TerrainDev-Titulo-v28e-jugadores-registro.w3x
SUMS
# Objetos: iguales en las seis bases; se hacen una vez.
for f in war3map.w3a; do
  $W extract TerrainDev-Titulo-v28e.w3x "$f" -o $P/$f > /dev/null || exit 1
  for v in v28e-intro-original v28e-prueba v28e-lan v28e-jugadores v28e-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v28f.py $P/war3map.w3a $P/w3a || exit 1
python3 -I scripts/objetos_v28f.py $P/war3map.w3a $P/w3a2 > /dev/null || exit 1
cmp -s $P/w3a $P/w3a2 || { echo "w3a distinto en dos pasadas"; exit 1; }
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3a $P/w3a >> $P/lista.tsv
for par in "v28e v28f" "v28e-intro-original v28f-intro-original" "v28e-prueba v28f-prueba" "v28e-lan v28f-lan" \
           "v28e-jugadores v28f-jugadores" "v28e-jugadores-registro v28f-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28f.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28f.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.w3a'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3a')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28f-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28f-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28f-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28f-lan/map.cfg
mkdir -p $P/jrx v28f-4j; $W mpq extract-all TerrainDev-Titulo-v28f-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28f-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28f-4j/map.cfg
[ "$(diff $P/4j.cfg v28f-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28f-4j/map.cfg
mkdir -p v28f-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28f-2j/map.cfg
[ "$(diff $P/4j.cfg v28f-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28f-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28f-4jb/map.cfg
[ "$(diff $P/4j.cfg v28f-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28f v28f-intro-original v28f-prueba v28f-jugadores v28f-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
