#!/bin/bash
# v27z (30/11/2026), sobre v27y: Fénix con los efectos y sonidos de DotA 6.83d (rayo SRAY, sol de la Supernova,
# espíritus FireSpirit_2, estela de Icarus, explosión final mayor) y vuelo a 150 con Amrf (v27z.py, objetos_v27z.py).
# Imports nuevos: 7 modelos y DrainManaLightning.blp de DotA (fuentes/v27z) y la fila SRAY en Splats\LightningData.slk.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v27z-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
95dce956e9fc65ffa76a96a4cb90ac19a2b37489cd93fbf7b79aa6ccc562a7e3  TerrainDev-Titulo-v27y.w3x
ce52a7c2e4cfff07ea39c02f61c89b27e6034d1758f0745f1d7b06801895ce4e  TerrainDev-Titulo-v27y-intro-original.w3x
2cc13a4a12d2829d290bab8741ee34bbc7fbbbe6aee8cf6504844516262c9d32  TerrainDev-Titulo-v27y-prueba.w3x
390c94db3828a7591858f491487a810d79b6ea0ea5ad08ccba076b6b823e1f36  TerrainDev-Titulo-v27y-lan.w3x
4af7757f106a6cb5e5d3c463593efc0224f1c73b6fc5988d5fe30aa2c6a31225  TerrainDev-Titulo-v27y-jugadores.w3x
ce5c3a2023c10ef06e2448b572a3154f0a9f1feb0b6f3fd4da0fec0f673e3e2c  TerrainDev-Titulo-v27y-jugadores-registro.w3x
SUMS
(cd fuentes/v27z && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v27z distintas"; exit 1; }
# Objetos, imp y rayos: iguales en las seis bases; se hacen una vez.
for f in war3map.w3u war3map.imp 'Splats\LightningData.slk'; do
  n=$(echo "$f" | tr '\\' '_')
  $W extract TerrainDev-Titulo-v27y.w3x "$f" -o $P/$n > /dev/null || exit 1
  for v in v27y-intro-original v27y-prueba v27y-lan v27y-jugadores v27y-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$n || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v27z.py $P/war3map.w3u $P/w3u || exit 1
python3 -I scripts/objetos_v27z.py $P/war3map.w3u $P/w3u2 > /dev/null || exit 1
cmp -s $P/w3u $P/w3u2 || { echo "w3u distinto en dos pasadas"; exit 1; }
# Rayo SRAY de DotA (mismos valores que su LightningData.slk), fila 26.
python3 -I - $P/Splats_LightningData.slk $P/slk <<'PYEOF' || exit 1
import sys
t = open(sys.argv[1], 'rb').read().decode('latin-1')
assert t.count('B;Y25;X14;D0\r\n') == 1 and '"SRAY"' not in t and t.endswith('E\r\n') and 'Y26' not in t
fila = ['C;X1;Y26;K"SRAY"', 'C;X2;K"SunRay"', 'C;X3;K"war3mapImported"', 'C;X4;K"DrainManaLightning.blp"',
        'C;X5;K50', 'C;X6;K40', 'C;X7;K255', 'C;X8;K255', 'C;X9;K255', 'C;X10;K255', 'C;X11;K0.01', 'C;X12;K-0.8',
        'C;X13;K2', 'C;X14;K1']
t = t.replace('B;Y25;X14;D0', 'B;Y26;X14;D0')[:-len('E\r\n')] + '\r\n'.join(fila) + '\r\nE\r\n'
open(sys.argv[2], 'wb').write(t.encode('latin-1'))
PYEOF
python3 -I - $P/war3map.imp $P/imp <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = ['war3mapImported\\' + f for f in ('OrbFireX.mdx', 'Warmth.mdx', 'PhoenixDown_2.mdx', 'FireSpirit_2.mdx',
                                           'FireNova2.mdx', 'Firaga_2.mdx', 'FireRayTarget.mdx', 'DrainManaLightning.blp')]
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
PYEOF
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.imp $P/imp 'Splats\LightningData.slk' $P/slk >> $P/lista.tsv
for f in OrbFireX.mdx Warmth.mdx PhoenixDown_2.mdx FireSpirit_2.mdx FireNova2.mdx Firaga_2.mdx FireRayTarget.mdx DrainManaLightning.blp; do
  printf '%s\t%s\n' "war3mapImported\\$f" fuentes/v27z/$f >> $P/lista.tsv
done
for par in "v27y v27z" "v27y-intro-original v27z-intro-original" "v27y-prueba v27z-prueba" "v27y-lan v27z-lan" \
           "v27y-jugadores v27z-jugadores" "v27y-jugadores-registro v27z-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27z.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27z.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
nuevos={'war3mapImported\\\\'+f for f in ('OrbFireX.mdx','Warmth.mdx','PhoenixDown_2.mdx','FireSpirit_2.mdx','FireNova2.mdx','Firaga_2.mdx','FireRayTarget.mdx','DrainManaLightning.blp')}
assert dif=={'war3map.j','war3map.w3u','war3map.imp','Splats\\\\LightningData.slk'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, imp, LightningData.slk; 8 nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27z-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27z-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27z-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27z-lan/map.cfg
mkdir -p $P/jrx v27z-4j; $W mpq extract-all TerrainDev-Titulo-v27z-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27z-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27z-4j/map.cfg
[ "$(diff $P/4j.cfg v27z-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27z-4j/map.cfg
mkdir -p v27z-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27z-2j/map.cfg
[ "$(diff $P/4j.cfg v27z-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v27z-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27z-4jb/map.cfg
[ "$(diff $P/4j.cfg v27z-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27z v27z-intro-original v27z-prueba v27z-jugadores v27z-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
