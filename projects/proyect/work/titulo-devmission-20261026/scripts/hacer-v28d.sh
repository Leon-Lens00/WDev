#!/bin/bash
# v28d (30/11/2026), sobre v28c: E del Fénix rehecha (copias que orbitan el blanco, choque como la Q, punta 400,
# espíritus de W al final) (v28d.py) y su texto (objetos_v28d.py). Sin imports nuevos.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28d-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
bbac06307f6e92f9ff743657c5c228525988464449396fc0d63bdc1c14916ab3  TerrainDev-Titulo-v28c.w3x
e03252eda646a57352c7cbfe440fe1f0ed8c485d5907defe0aefa6d38404ce8a  TerrainDev-Titulo-v28c-intro-original.w3x
35706fc91c17da14da2146793cdc9d3a41113bedd6bb73b757d817c98ca960f4  TerrainDev-Titulo-v28c-prueba.w3x
c9a54da19bf3270240f955e510e59118bd7df7b2695ce8e844a07740751cf86b  TerrainDev-Titulo-v28c-lan.w3x
c3b32bdc192fa310e1646289c6e1109f1e78fb2591aaa7accaa07e4dd4b80b75  TerrainDev-Titulo-v28c-jugadores.w3x
8356b06d56ef8e6482bf1084d9bcda7c6fa35f8b0b75342fdfefe05c95b3b578  TerrainDev-Titulo-v28c-jugadores-registro.w3x
SUMS
# Objetos: iguales en las seis bases; se hacen una vez.
for f in war3map.w3a; do
  $W extract TerrainDev-Titulo-v28c.w3x "$f" -o $P/$f > /dev/null || exit 1
  for v in v28c-intro-original v28c-prueba v28c-lan v28c-jugadores v28c-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v28d.py $P/war3map.w3a $P/w3a || exit 1
python3 -I scripts/objetos_v28d.py $P/war3map.w3a $P/w3a2 > /dev/null || exit 1
cmp -s $P/w3a $P/w3a2 || { echo "w3a distinto en dos pasadas"; exit 1; }
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3a $P/w3a >> $P/lista.tsv
for par in "v28c v28d" "v28c-intro-original v28d-intro-original" "v28c-prueba v28d-prueba" "v28c-lan v28d-lan" \
           "v28c-jugadores v28d-jugadores" "v28c-jugadores-registro v28d-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28d.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28d.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28d-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28d-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28d-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28d-lan/map.cfg
mkdir -p $P/jrx v28d-4j; $W mpq extract-all TerrainDev-Titulo-v28d-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28d-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28d-4j/map.cfg
[ "$(diff $P/4j.cfg v28d-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28d-4j/map.cfg
mkdir -p v28d-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28d-2j/map.cfg
[ "$(diff $P/4j.cfg v28d-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28d-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28d-4jb/map.cfg
[ "$(diff $P/4j.cfg v28d-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28d v28d-intro-original v28d-prueba v28d-jugadores v28d-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
