#!/bin/bash
# v28q (30/11/2026), sobre v28p: Raising Heart al tamaño de TwilightsEve (v28q.py y RhRayo de modelos_v28q.cjs),
# pasivas de Ivan, Fénix y Cairne sólo por disparo, Plumas con Icarus Dive, Fénix oculto en el huevo. Objetos sin cambios.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28q-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
28115b0bd3057dcf9f4affebe885a0b09bde8ef36f07ab3b518b5590be1c9bb8  TerrainDev-Titulo-v28p.w3x
acde55b602102acf69c04833e1aade265b854e0530b1c1e874cb7589e21bb529  TerrainDev-Titulo-v28p-intro-original.w3x
777ba0be8a118f5bd8d0cfdb6ebe35efc2af32a65783373f479bb0ead612f18d  TerrainDev-Titulo-v28p-prueba.w3x
61f01c818f81b7e1d545acfbce2e4b27c7a83f22e0588c8b7205d543befc57c3  TerrainDev-Titulo-v28p-lan.w3x
9b58970e26fc299419814b6c923970e8c078a9fad5e92c1dd9941a379cf2b704  TerrainDev-Titulo-v28p-jugadores.w3x
1dc1bc265cd4a366759e92df3ade5163d7fe17f316a3344670cadc9e7b6a70eb  TerrainDev-Titulo-v28p-jugadores-registro.w3x
SUMS
(cd fuentes/v28p && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v28p distintas"; exit 1; }
for d in r1 r2; do
  node scripts/modelos_v28q.cjs fuentes/v28p $P/$d > $P/$d.log || exit 1
done
cat $P/r1.log
cmp -s $P/r1/RhRayo.mdx $P/r2/RhRayo.mdx || { echo "RhRayo distinto en dos pasadas"; exit 1; }
for f in RhCirculo.mdx RhCirculoV.mdx; do
  $W extract TerrainDev-Titulo-v28p.w3x "war3mapImported\\$f" -o $P/x > /dev/null && cmp -s $P/x $P/r1/$f || { echo "$f no es el de v28p"; exit 1; }
done
: > $P/lista.tsv
printf '%s\t%s\n' 'war3mapImported\RhRayo.mdx' $P/r1/RhRayo.mdx >> $P/lista.tsv
for par in "v28p v28q" "v28p-intro-original v28q-intro-original" "v28p-prueba v28q-prueba" "v28p-lan v28q-lan" \
           "v28p-jugadores v28q-jugadores" "v28p-jugadores-registro v28q-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28q.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28q.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3mapImported\\\\RhRayo.mdx'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j y RhRayo.mdx')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28q-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28q-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28q-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28q-lan/map.cfg
mkdir -p $P/jrx v28q-4j; $W mpq extract-all TerrainDev-Titulo-v28q-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28q-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28q-4j/map.cfg
[ "$(diff $P/4j.cfg v28q-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28q-4j/map.cfg
mkdir -p v28q-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28q-2j/map.cfg
[ "$(diff $P/4j.cfg v28q-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28q-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28q-4jb/map.cfg
[ "$(diff $P/4j.cfg v28q-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28q v28q-intro-original v28q-prueba v28q-jugadores v28q-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
