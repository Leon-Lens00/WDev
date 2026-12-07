#!/bin/bash
# v28z (01/12/2026), sobre v28y: Apoyo por radio también en la R (2 aviones en órbita que se abren), Fénix más arriba
# en el MVP y el Soldado sin habla en la selección (v28z.py); recargas del Soldado ×1,35
# (objetos_v28z.py); retrato animado del Soldado con su Stand (retrato_soldado_v28z.cjs, Marine de fuentes/v28x).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28z-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
6ce666842a3a75835800579fda1fdb6e4300910d736ea90b72142eebd1dbc11e  TerrainDev-Titulo-v28y.w3x
4db44b78349c1c651983414d2a187ec0e99b530ce0ae6d24b266d2c13f686978  TerrainDev-Titulo-v28y-intro-original.w3x
9aa57d9bf04357caec3114d96f092f2441f1906e93d083db47b6533d0d109fa7  TerrainDev-Titulo-v28y-prueba.w3x
5115e05215a80a8ec8003d93b042fd559c1309f2feed19d9341fb7b1de320a48  TerrainDev-Titulo-v28y-lan.w3x
c0dc684cf08dc45df5ab0546948f1f1a98609d52827021ff103f141cbf423b86  TerrainDev-Titulo-v28y-jugadores.w3x
1d3bd1849872bc1c6e8d7f9104b79c955accfee5391f005ede55d4281335b646  TerrainDev-Titulo-v28y-jugadores-registro.w3x
SUMS
(cd fuentes/v28x && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v28x distintas"; exit 1; }
for f in war3map.w3a "war3mapImported\\RetratoSoldado.mdx"; do
  $W extract TerrainDev-Titulo-v28y.w3x "$f" -o "$P/base/${f##*\\}" > /dev/null || exit 1
  for v in v28y-intro-original v28y-prueba v28y-lan v28y-jugadores v28y-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro "$P/base/${f##*\\}" || { echo "$v: $f distinto"; exit 1; }
  done
done
B0=$P/base
python3 -I scripts/objetos_v28z.py $B0/war3map.w3a $P/w3a || exit 1
python3 -I scripts/objetos_v28z.py $B0/war3map.w3a $P/w3a2 > /dev/null || exit 1
cmp -s $P/w3a $P/w3a2 || { echo "w3a distinto en dos pasadas"; exit 1; }
for d in r1 r2; do node scripts/retrato_soldado_v28z.cjs $P/$d > $P/$d.log 2>/dev/null || exit 1; done
cmp -s $P/r1/RetratoSoldado.mdx $P/r2/RetratoSoldado.mdx || { echo "retrato distinto en dos pasadas"; exit 1; }
python3 -I -c "import json,sys;r=json.load(open(sys.argv[1]))['RetratoSoldado'];print('retrato', r['bytes'], 'bytes, error final', round(r['final']['rms'],3), round(r['final']['max'],3), 'horneados', r['baked']['vertices'], 'sin hornear', r.get('sinHornear',0))" $P/r1/ajuste.json || exit 1
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3a $P/w3a "war3mapImported\\RetratoSoldado.mdx" $P/r1/RetratoSoldado.mdx >> $P/lista.tsv
for par in "v28y v28z" "v28y-intro-original v28z-intro-original" "v28y-prueba v28z-prueba" "v28y-lan v28z-lan" \
           "v28y-jugadores v28z-jugadores" "v28y-jugadores-registro v28z-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28z.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28z.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.w3a','war3mapImported\\\\RetratoSoldado.mdx'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3a y RetratoSoldado.mdx')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28z-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28z-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28z-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28z-lan/map.cfg
mkdir -p $P/jrx v28z-4j; $W mpq extract-all TerrainDev-Titulo-v28z-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28z-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28z-4j/map.cfg
[ "$(diff $P/4j.cfg v28z-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28z-4j/map.cfg
mkdir -p v28z-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28z-2j/map.cfg
[ "$(diff $P/4j.cfg v28z-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28z-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28z-4jb/map.cfg
[ "$(diff $P/4j.cfg v28z-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28z v28z-intro-original v28z-prueba v28z-jugadores v28z-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
