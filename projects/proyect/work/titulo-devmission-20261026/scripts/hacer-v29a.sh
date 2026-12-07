#!/bin/bash
# v29a (01/12/2026), sobre v28z: sólo el retrato animado del Soldado con la ruta de textura del mapa
# (war3mapImported\SldRanger.blp; en v28z pedía US_Ranger.BLP, que no existe, y no se veía). retrato_soldado_v29a.cjs.
# El j y los objetos quedan como en v28z.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29a-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
a28674ec6bd088d18728ab72d9712a8ba9c6e3c92dc31d9c494843df2b7beaee  TerrainDev-Titulo-v28z.w3x
b35b54a3ef00e116256045e8281c31282a5f51a531a025a51dcb0c29ee8c6cc9  TerrainDev-Titulo-v28z-intro-original.w3x
58e54f8adfd5d79549b5fd8f2bc65a4a577e521baa0719675691c122c8074c83  TerrainDev-Titulo-v28z-prueba.w3x
f937e9494669e516a15fff5a6dcbcad24d652d00852cc72c4b19d1e6c573bde8  TerrainDev-Titulo-v28z-lan.w3x
17eebbf6a5aa0cafdaccf58946996685891ef71f4219c39296ee7f2aecc8d73a  TerrainDev-Titulo-v28z-jugadores.w3x
e871195d872dc689227831f4a4e7ca1b1eda443c8b4b8e1861cd93b49f4e4e4b  TerrainDev-Titulo-v28z-jugadores-registro.w3x
SUMS
(cd fuentes/v28x && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v28x distintas"; exit 1; }
for f in "war3mapImported\\RetratoSoldado.mdx"; do
  $W extract TerrainDev-Titulo-v28z.w3x "$f" -o "$P/base/${f##*\\}" > /dev/null || exit 1
  for v in v28z-intro-original v28z-prueba v28z-lan v28z-jugadores v28z-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro "$P/base/${f##*\\}" || { echo "$v: $f distinto"; exit 1; }
  done
done
B0=$P/base
for d in r1 r2; do node scripts/retrato_soldado_v29a.cjs $P/$d > $P/$d.log 2>/dev/null || exit 1; done
cmp -s $P/r1/RetratoSoldado.mdx $P/r2/RetratoSoldado.mdx || { echo "retrato distinto en dos pasadas"; exit 1; }
strings $P/r1/RetratoSoldado.mdx | grep -qx 'war3mapImported\\SldRanger.blp' || { echo "retrato sin SldRanger.blp"; exit 1; }
python3 -I -c "import json,sys;r=json.load(open(sys.argv[1]))['RetratoSoldado'];print('retrato', r['bytes'], 'bytes, error final', round(r['final']['rms'],3), round(r['final']['max'],3), 'horneados', r['baked']['vertices'], 'sin hornear', r.get('sinHornear',0))" $P/r1/ajuste.json || exit 1
: > $P/lista.tsv
printf '%s\t%s\n' "war3mapImported\\RetratoSoldado.mdx" $P/r1/RetratoSoldado.mdx >> $P/lista.tsv
for par in "v28z v29a" "v28z-intro-original v29a-intro-original" "v28z-prueba v29a-prueba" "v28z-lan v29a-lan" \
           "v28z-jugadores v29a-jugadores" "v28z-jugadores-registro v29a-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  cp $Bv/war3map.j $N/war3map.j || exit 1
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x || exit 1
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
assert dif=={'war3mapImported\\\\RetratoSoldado.mdx'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difiere sólo RetratoSoldado.mdx')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v29a-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v29a-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v29a-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v29a-lan/map.cfg
mkdir -p $P/jrx v29a-4j; $W mpq extract-all TerrainDev-Titulo-v29a-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v29a-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29a-4j/map.cfg
[ "$(diff $P/4j.cfg v29a-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v29a-4j/map.cfg
mkdir -p v29a-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29a-2j/map.cfg
[ "$(diff $P/4j.cfg v29a-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v29a-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29a-4jb/map.cfg
[ "$(diff $P/4j.cfg v29a-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v29a v29a-intro-original v29a-prueba v29a-jugadores v29a-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
