#!/bin/bash
# v28n (30/11/2026), sobre v28m: la R de Ivan trae su planeta, que crece con el área, suelta las explosiones del
# original y estalla al final (v28n.py); texto de AIq4 (objetos_v28n.py); retrato del Fénix con su fondo rojo y un
# habla más suave (retrato_v28n.cjs).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28n-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
7a80849aff517f52f88a56f52d516d26034011813fc73151f6c09101ba253400  TerrainDev-Titulo-v28m.w3x
60ff526826d7deb5c9b8ff9e2f1f92dcded6e19686eec658993aecce6235c84c  TerrainDev-Titulo-v28m-intro-original.w3x
bba206715a3a37d0564abbb83a44d11f7a67f776394ff3a2854339a5a6670a10  TerrainDev-Titulo-v28m-prueba.w3x
a3ccaa737e0a4a42bbdbe9beee841f9c2fba9e507814c30f3cf0000e576424f6  TerrainDev-Titulo-v28m-lan.w3x
9935f701f79a8564e4637decb0661850103c76f5b4cd8c7536757bb1ac802f5d  TerrainDev-Titulo-v28m-jugadores.w3x
3bc279cde9beea0a656583150d4abb69c12a5abea02f2ffe6f487779eac62572  TerrainDev-Titulo-v28m-jugadores-registro.w3x
SUMS
: > $P/lista.tsv
# Objetos: iguales en las seis bases; se hacen una vez.
for g in war3map.w3a; do
  $W extract TerrainDev-Titulo-v28m.w3x "$g" -o $P/base1 > /dev/null || exit 1
  for v in v28m-intro-original v28m-prueba v28m-lan v28m-jugadores v28m-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$g" -o $P/otro > /dev/null && cmp -s $P/otro $P/base1 || { echo "$v: $g distinto"; exit 1; }
  done
done
$W extract TerrainDev-Titulo-v28m.w3x war3map.w3a -o $P/war3map.w3a > /dev/null || exit 1
python3 -I scripts/objetos_v28n.py $P/war3map.w3a $P/w3a || exit 1
python3 -I scripts/objetos_v28n.py $P/war3map.w3a $P/w3a2 > /dev/null || exit 1
cmp -s $P/w3a $P/w3a2 || { echo "w3a distinto en dos pasadas"; exit 1; }
printf '%s\t%s\n' war3map.w3a $P/w3a >> $P/lista.tsv
# Retratos animados (retrato_v28n.cjs sobre los originales de fuentes/v27g y v27x), dos veces e iguales.
(cd fuentes/v27g && sha256sum -c --quiet SHA256SUMS) && (cd fuentes/v27x && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes distintas"; exit 1; }
for d in r1 r2; do
  node scripts/retrato_v28n.cjs $P/$d 25 > $P/$d.log 2> $P/$d.err || { cat $P/$d.err; exit 1; }
done
for f in RetratoIvan.mdx RetratoFenix.mdx; do cmp -s $P/r1/$f $P/r2/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
for v in v28m-intro-original v28m-prueba v28m-lan v28m-jugadores v28m-jugadores-registro; do
  for f in RetratoIvan.mdx RetratoFenix.mdx; do
    $W extract TerrainDev-Titulo-v28m.w3x "war3mapImported\\$f" -o $P/a > /dev/null && $W extract TerrainDev-Titulo-$v.w3x "war3mapImported\\$f" -o $P/b > /dev/null && cmp -s $P/a $P/b || { echo "$v: $f distinto"; exit 1; }
  done
done
cat $P/r1/ajuste.json | python3 -I -c "import json,sys;d=json.load(sys.stdin);[print(k,'rms',round(v['final']['rms'],3),'máx',round(v['final']['max'],3),'bytes',v['bytes']) for k,v in d.items()]"
printf '%s\t%s\n' 'war3mapImported\RetratoIvan.mdx' $P/r1/RetratoIvan.mdx 'war3mapImported\RetratoFenix.mdx' $P/r1/RetratoFenix.mdx >> $P/lista.tsv
for par in "v28m v28n" "v28m-intro-original v28n-intro-original" "v28m-prueba v28n-prueba" "v28m-lan v28n-lan" \
           "v28m-jugadores v28n-jugadores" "v28m-jugadores-registro v28n-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28n.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28n.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.w3a','war3mapImported\\\\RetratoFenix.mdx'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3a y el retrato del Fénix (Ivan igual)')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28n-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28n-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28n-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28n-lan/map.cfg
mkdir -p $P/jrx v28n-4j; $W mpq extract-all TerrainDev-Titulo-v28n-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28n-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28n-4j/map.cfg
[ "$(diff $P/4j.cfg v28n-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28n-4j/map.cfg
mkdir -p v28n-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28n-2j/map.cfg
[ "$(diff $P/4j.cfg v28n-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28n-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28n-4jb/map.cfg
[ "$(diff $P/4j.cfg v28n-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28n v28n-intro-original v28n-prueba v28n-jugadores v28n-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
