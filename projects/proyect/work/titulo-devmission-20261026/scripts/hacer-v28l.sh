#!/bin/bash
# v28l (30/11/2026), sobre v28k: retratos animados de Ivan y el Fénix (reposo y habla, retrato_v28l.cjs) y voces del
# Fénix en la selección (v28l.py). Cambian el j y los dos retratos importados (mismas rutas).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28l-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
8af9f24ac909f4033dc6490d47d86d9e2975f9e92e95701eac56932c56ccc015  TerrainDev-Titulo-v28k.w3x
29a216e067f0873efc27e1cc50d8ed23fe84c1554cb1ba299202ccfd50d8a5bd  TerrainDev-Titulo-v28k-intro-original.w3x
66cb3095764f1add6c4bd2767d8a24a6d71a5eb831a2b3773613af08b4e372f5  TerrainDev-Titulo-v28k-prueba.w3x
e9f85466612a3501319e7a14ea6b066d9a145c1678f2db0759da57f3c8ddbf7f  TerrainDev-Titulo-v28k-lan.w3x
43fb538877e5b7a1cc3bf31889731ea1b55cccf46b85a787af17fbf04994b974  TerrainDev-Titulo-v28k-jugadores.w3x
ebf8eac27ddf8ded84d4ef884ecc6125271c34e4549fb9474b062c49c6a6b645  TerrainDev-Titulo-v28k-jugadores-registro.w3x
SUMS
: > $P/lista.tsv
# Retratos animados (retrato_v28l.cjs sobre los originales de fuentes/v27g y v27x), dos veces e iguales.
(cd fuentes/v27g && sha256sum -c --quiet SHA256SUMS) && (cd fuentes/v27x && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes distintas"; exit 1; }
for d in r1 r2; do
  node scripts/retrato_v28l.cjs $P/$d 25 > $P/$d.log 2> $P/$d.err || { cat $P/$d.err; exit 1; }
done
for f in RetratoIvan.mdx RetratoFenix.mdx; do cmp -s $P/r1/$f $P/r2/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
for v in v28k-intro-original v28k-prueba v28k-lan v28k-jugadores v28k-jugadores-registro; do
  for f in RetratoIvan.mdx RetratoFenix.mdx; do
    $W extract TerrainDev-Titulo-v28k.w3x "war3mapImported\\$f" -o $P/a > /dev/null && $W extract TerrainDev-Titulo-$v.w3x "war3mapImported\\$f" -o $P/b > /dev/null && cmp -s $P/a $P/b || { echo "$v: $f distinto"; exit 1; }
  done
done
cat $P/r1/ajuste.json | python3 -I -c "import json,sys;d=json.load(sys.stdin);[print(k,'rms',round(v['final']['rms'],3),'máx',round(v['final']['max'],3),'bytes',v['bytes']) for k,v in d.items()]"
printf '%s\t%s\n' 'war3mapImported\RetratoIvan.mdx' $P/r1/RetratoIvan.mdx 'war3mapImported\RetratoFenix.mdx' $P/r1/RetratoFenix.mdx >> $P/lista.tsv
for par in "v28k v28l" "v28k-intro-original v28l-intro-original" "v28k-prueba v28l-prueba" "v28k-lan v28l-lan" \
           "v28k-jugadores v28l-jugadores" "v28k-jugadores-registro v28l-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28l.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28l.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3mapImported\\\\RetratoIvan.mdx','war3mapImported\\\\RetratoFenix.mdx'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j y 2 retratos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28l-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28l-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28l-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28l-lan/map.cfg
mkdir -p $P/jrx v28l-4j; $W mpq extract-all TerrainDev-Titulo-v28l-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28l-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28l-4j/map.cfg
[ "$(diff $P/4j.cfg v28l-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28l-4j/map.cfg
mkdir -p v28l-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28l-2j/map.cfg
[ "$(diff $P/4j.cfg v28l-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28l-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28l-4jb/map.cfg
[ "$(diff $P/4j.cfg v28l-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28l v28l-intro-original v28l-prueba v28l-jugadores v28l-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
