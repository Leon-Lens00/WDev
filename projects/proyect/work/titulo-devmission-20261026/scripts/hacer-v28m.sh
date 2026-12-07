#!/bin/bash
# v28m (30/11/2026), sobre v28l: daños del Fénix al nivel de Cairne/Tauren/Ivan, ondas a la medida del área, un solo
# rayo del cielo (SRAZ nuevo, ancho 300), hasta 5 espíritus, R de Ivan que frena en lugar de atraer con efectos que
# crecen (v28m.py); textos de AFq2 y AIq4 (objetos_v28m.py); retratos con el encuadre del nativo (retrato_v28m.cjs).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28m-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
91a8cc23d3c46883328454e8460152ead990ccc5cde59f26f4cd3345c0935e8f  TerrainDev-Titulo-v28l.w3x
a2adcdcc069a05d537ed6d4cfd16130b4467b69683d0de8cad98833777ecf197  TerrainDev-Titulo-v28l-intro-original.w3x
2209187a2bace4f619a4f0bbf82563cac9997b671c78f7d322c1d786562ba2b5  TerrainDev-Titulo-v28l-prueba.w3x
e391fe6ba7f51f0557f1fe8dd473b2bf23c630cb0af4dbfef4599c24a6f2cdd9  TerrainDev-Titulo-v28l-lan.w3x
17c482a06b9c381a8597028c777a995fedce2d4d910eee0e87a2b8bf92e2a487  TerrainDev-Titulo-v28l-jugadores.w3x
3f406817efc33cc789cd9b0384911f8f462f5bd00b8797313b11c5ad75675547  TerrainDev-Titulo-v28l-jugadores-registro.w3x
SUMS
: > $P/lista.tsv
# Objetos y rayos: iguales en las seis bases; se hacen una vez.
f='Splats\LightningData.slk'
for g in war3map.w3a "$f"; do
  $W extract TerrainDev-Titulo-v28l.w3x "$g" -o $P/base1 > /dev/null || exit 1
  for v in v28l-intro-original v28l-prueba v28l-lan v28l-jugadores v28l-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$g" -o $P/otro > /dev/null && cmp -s $P/otro $P/base1 || { echo "$v: $g distinto"; exit 1; }
  done
done
$W extract TerrainDev-Titulo-v28l.w3x war3map.w3a -o $P/war3map.w3a > /dev/null || exit 1
python3 -I scripts/objetos_v28m.py $P/war3map.w3a $P/w3a || exit 1
python3 -I scripts/objetos_v28m.py $P/war3map.w3a $P/w3a2 > /dev/null || exit 1
cmp -s $P/w3a $P/w3a2 || { echo "w3a distinto en dos pasadas"; exit 1; }
printf '%s\t%s\n' war3map.w3a $P/w3a >> $P/lista.tsv
$W extract TerrainDev-Titulo-v28l.w3x "$f" -o $P/slk0 > /dev/null || exit 1
python3 -I - $P/slk0 $P/slk <<'PYEOF' || exit 1
import sys
t = open(sys.argv[1], 'rb').read().decode('latin-1')
assert t.count('B;Y28;X14;D0\r\n') == 1 and '"SRAX"' in t and '"SRAZ"' not in t and t.endswith('E\r\n') and 'Y29' not in t
# Como SRAX pero ancho 300: el rayo único del espíritu grande.
fila = ['C;X1;Y29;K"SRAZ"', 'C;X2;K"SunRayWidest"', 'C;X3;K"war3mapImported"', 'C;X4;K"DrainManaLightning.blp"',
        'C;X5;K80', 'C;X6;K300', 'C;X7;K255', 'C;X8;K255', 'C;X9;K255', 'C;X10;K255', 'C;X11;K0.01', 'C;X12;K-0.8',
        'C;X13;K2', 'C;X14;K1']
t = t.replace('B;Y28;X14;D0', 'B;Y29;X14;D0')[:-len('E\r\n')] + '\r\n'.join(fila) + '\r\nE\r\n'
open(sys.argv[2], 'wb').write(t.encode('latin-1'))
PYEOF
printf '%s\t%s\n' "$f" $P/slk >> $P/lista.tsv
# Retratos animados (retrato_v28m.cjs sobre los originales de fuentes/v27g y v27x), dos veces e iguales.
(cd fuentes/v27g && sha256sum -c --quiet SHA256SUMS) && (cd fuentes/v27x && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes distintas"; exit 1; }
for d in r1 r2; do
  node scripts/retrato_v28m.cjs $P/$d 25 > $P/$d.log 2> $P/$d.err || { cat $P/$d.err; exit 1; }
done
for f in RetratoIvan.mdx RetratoFenix.mdx; do cmp -s $P/r1/$f $P/r2/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
for v in v28l-intro-original v28l-prueba v28l-lan v28l-jugadores v28l-jugadores-registro; do
  for f in RetratoIvan.mdx RetratoFenix.mdx; do
    $W extract TerrainDev-Titulo-v28l.w3x "war3mapImported\\$f" -o $P/a > /dev/null && $W extract TerrainDev-Titulo-$v.w3x "war3mapImported\\$f" -o $P/b > /dev/null && cmp -s $P/a $P/b || { echo "$v: $f distinto"; exit 1; }
  done
done
cat $P/r1/ajuste.json | python3 -I -c "import json,sys;d=json.load(sys.stdin);[print(k,'rms',round(v['final']['rms'],3),'máx',round(v['final']['max'],3),'bytes',v['bytes']) for k,v in d.items()]"
printf '%s\t%s\n' 'war3mapImported\RetratoIvan.mdx' $P/r1/RetratoIvan.mdx 'war3mapImported\RetratoFenix.mdx' $P/r1/RetratoFenix.mdx >> $P/lista.tsv
for par in "v28l v28m" "v28l-intro-original v28m-intro-original" "v28l-prueba v28m-prueba" "v28l-lan v28m-lan" \
           "v28l-jugadores v28m-jugadores" "v28l-jugadores-registro v28m-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28m.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28m.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.w3a','Splats\\\\LightningData.slk','war3mapImported\\\\RetratoIvan.mdx','war3mapImported\\\\RetratoFenix.mdx'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3a, slk y 2 retratos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28m-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28m-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28m-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28m-lan/map.cfg
mkdir -p $P/jrx v28m-4j; $W mpq extract-all TerrainDev-Titulo-v28m-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28m-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28m-4j/map.cfg
[ "$(diff $P/4j.cfg v28m-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28m-4j/map.cfg
mkdir -p v28m-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28m-2j/map.cfg
[ "$(diff $P/4j.cfg v28m-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28m-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28m-4jb/map.cfg
[ "$(diff $P/4j.cfg v28m-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28m v28m-intro-original v28m-prueba v28m-jugadores v28m-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
