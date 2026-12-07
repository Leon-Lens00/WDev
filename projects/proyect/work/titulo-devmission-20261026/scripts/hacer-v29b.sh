#!/bin/bash
# v29b (01/12/2026), sobre v29a: 8 barriles explosivos alrededor de la torreta (v29b.py), descripción de ASq2
# (objetos_v29b.py) y retrato del Soldado con la secuencia Portrait del juego (retrato_soldado_v29b.cjs).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29b-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
5d66368b8747bd89e5dedeb9cd802962c929e7e13a501d71304726d85720d657  TerrainDev-Titulo-v29a.w3x
9a52831a2a32b5f8baec751ad93c2bcc2192a137db2864cc76afdb96596af3fd  TerrainDev-Titulo-v29a-intro-original.w3x
ee7864ff8f47d70d3e176d0452e5f046c00d23c1c7949b7989ef9b5f18a44e3e  TerrainDev-Titulo-v29a-prueba.w3x
e87d5315aefd068fbc2967596067fc47f75f84c43f90ad6bf5d28d2622d9e9e3  TerrainDev-Titulo-v29a-lan.w3x
be42e94385ca396e2f2d65f2e2f344ba7f7baddcf0e1178309e3ea3622a1c625  TerrainDev-Titulo-v29a-jugadores.w3x
2d14cb6f1d2c01f1498a7d1d1503b32dd6e1fabc6a61dd52ab3306f3d9070800  TerrainDev-Titulo-v29a-jugadores-registro.w3x
SUMS
(cd fuentes/v28x && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v28x distintas"; exit 1; }
for f in war3map.w3a "war3mapImported\\RetratoSoldado.mdx"; do
  $W extract TerrainDev-Titulo-v29a.w3x "$f" -o "$P/base/${f##*\\}" > /dev/null || exit 1
  for v in v29a-intro-original v29a-prueba v29a-lan v29a-jugadores v29a-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro "$P/base/${f##*\\}" || { echo "$v: $f distinto"; exit 1; }
  done
done
B0=$P/base
python3 -I scripts/objetos_v29b.py $B0/war3map.w3a $P/w3a || exit 1
python3 -I scripts/objetos_v29b.py $B0/war3map.w3a $P/w3a2 > /dev/null || exit 1
cmp -s $P/w3a $P/w3a2 || { echo "w3a distinto en dos pasadas"; exit 1; }
for d in r1 r2; do node scripts/retrato_soldado_v29b.cjs $P/$d > $P/$d.log 2>/dev/null || exit 1; done
cmp -s $P/r1/RetratoSoldado.mdx $P/r2/RetratoSoldado.mdx || { echo "retrato distinto en dos pasadas"; exit 1; }
strings $P/r1/RetratoSoldado.mdx | grep -qx 'war3mapImported\\SldRanger.blp' || { echo "retrato sin SldRanger.blp"; exit 1; }
python3 -I -c "import json,sys;r=json.load(open(sys.argv[1]))['RetratoSoldado'];print('retrato', r['bytes'], 'bytes, error final', round(r['final']['rms'],3), round(r['final']['max'],3), 'horneados', r['baked']['vertices'], 'sin hornear', r.get('sinHornear',0))" $P/r1/ajuste.json || exit 1
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3a $P/w3a "war3mapImported\\RetratoSoldado.mdx" $P/r1/RetratoSoldado.mdx >> $P/lista.tsv
for par in "v29a v29b" "v29a-intro-original v29b-intro-original" "v29a-prueba v29b-prueba" "v29a-lan v29b-lan" \
           "v29a-jugadores v29b-jugadores" "v29a-jugadores-registro v29b-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29b.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v29b.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v29b-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v29b-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v29b-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v29b-lan/map.cfg
mkdir -p $P/jrx v29b-4j; $W mpq extract-all TerrainDev-Titulo-v29b-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v29b-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29b-4j/map.cfg
[ "$(diff $P/4j.cfg v29b-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v29b-4j/map.cfg
mkdir -p v29b-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29b-2j/map.cfg
[ "$(diff $P/4j.cfg v29b-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v29b-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29b-4jb/map.cfg
[ "$(diff $P/4j.cfg v29b-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v29b v29b-intro-original v29b-prueba v29b-jugadores v29b-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
