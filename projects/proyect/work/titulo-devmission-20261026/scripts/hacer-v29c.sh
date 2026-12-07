#!/bin/bash
# v29c (01/12/2026), sobre v29b: sólo el retrato del Soldado dentro de la abertura visible del marco
# (retrato_soldado_v29c.cjs). El j y los objetos quedan como en v29b.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29c-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
2036488a8c903172011398a9202876f1515ce0d8fe5e01ad5c9af6464a7f4cdf  TerrainDev-Titulo-v29b.w3x
76c721afd4d47cd05371081fc6fc3e14dc3ef20c8d688476743f988ca28abba5  TerrainDev-Titulo-v29b-intro-original.w3x
18699da358409361c095c36324fdd1a81cc9ee14bbff2caad3e9852932f582ad  TerrainDev-Titulo-v29b-prueba.w3x
82104e04d25f27c9931e1b3cb68cb6b6b9fdb48a54819540cf13190381a26dd3  TerrainDev-Titulo-v29b-lan.w3x
4befc03c4194d1f0bbe06dc106e0e21aab5e4cb35beb6fbfe90c874f630ef049  TerrainDev-Titulo-v29b-jugadores.w3x
b9019aaf0db21fc218efaffd86a26cb53088a57bfad846af63882f7e0b73910d  TerrainDev-Titulo-v29b-jugadores-registro.w3x
SUMS
(cd fuentes/v28x && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v28x distintas"; exit 1; }
for f in "war3mapImported\\RetratoSoldado.mdx"; do
  $W extract TerrainDev-Titulo-v29b.w3x "$f" -o "$P/base/${f##*\\}" > /dev/null || exit 1
  for v in v29b-intro-original v29b-prueba v29b-lan v29b-jugadores v29b-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro "$P/base/${f##*\\}" || { echo "$v: $f distinto"; exit 1; }
  done
done
B0=$P/base
for d in r1 r2; do node scripts/retrato_soldado_v29c.cjs $P/$d > $P/$d.log 2>/dev/null || exit 1; done
cmp -s $P/r1/RetratoSoldado.mdx $P/r2/RetratoSoldado.mdx || { echo "retrato distinto en dos pasadas"; exit 1; }
strings $P/r1/RetratoSoldado.mdx | grep -qx 'war3mapImported\\SldRanger.blp' || { echo "retrato sin SldRanger.blp"; exit 1; }
python3 -I -c "import json,sys;r=json.load(open(sys.argv[1]))['RetratoSoldado'];print('retrato', r['bytes'], 'bytes, error final', round(r['final']['rms'],3), round(r['final']['max'],3), 'horneados', r['baked']['vertices'], 'sin hornear', r.get('sinHornear',0))" $P/r1/ajuste.json || exit 1
: > $P/lista.tsv
printf '%s\t%s\n' "war3mapImported\\RetratoSoldado.mdx" $P/r1/RetratoSoldado.mdx >> $P/lista.tsv
for par in "v29b v29c" "v29b-intro-original v29c-intro-original" "v29b-prueba v29c-prueba" "v29b-lan v29c-lan" \
           "v29b-jugadores v29c-jugadores" "v29b-jugadores-registro v29c-jugadores-registro"; do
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
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v29c-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v29c-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v29c-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v29c-lan/map.cfg
mkdir -p $P/jrx v29c-4j; $W mpq extract-all TerrainDev-Titulo-v29c-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v29c-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29c-4j/map.cfg
[ "$(diff $P/4j.cfg v29c-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v29c-4j/map.cfg
mkdir -p v29c-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29c-2j/map.cfg
[ "$(diff $P/4j.cfg v29c-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v29c-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29c-4jb/map.cfg
[ "$(diff $P/4j.cfg v29c-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v29c v29c-intro-original v29c-prueba v29c-jugadores v29c-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
