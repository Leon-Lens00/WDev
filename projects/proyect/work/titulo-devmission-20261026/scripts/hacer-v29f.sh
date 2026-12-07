#!/bin/bash
# v29f (01/12/2026), sobre v29e: Yetix rehecho (v29f.py): Q 3 bolas con cubo de hielo, W muro de picos y abanico, E Yetix
# volador alimentado por bajas, R con pingüino girando, deslizantes, 3 Yetix voladores y anillos; Señuelo deslizante.
# Objetos: objetos_v29f.py (pieza hYk4 y descripciones). Imports: YtxSenda.mdx (IcePath de DotA 6.83d, fuentes/v29f) y
# YtxGemi.wav (YetixGemi.mp3 de fuentes/v29e en WAV mono 22050 para el sonido 3D).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29f-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
49ccc94cd73a7caa2aedc3fcd2c3a7351b5ba9b5b9790b9fb11f3ee1c9f2cc8e  TerrainDev-Titulo-v29e.w3x
dd2feb24e42cd6376a7555b47644f9a8ced8f41464ae2da974ff8dd969e02056  TerrainDev-Titulo-v29e-intro-original.w3x
cf62ff9fb0edb5e7c67072fb12cae67bec4a7e3c0822040bec77483b9799cd29  TerrainDev-Titulo-v29e-prueba.w3x
a4a739e35cbc8e53afd7da96fca9493e91da91d7bb2a5a41a139d7c91e7cf9ad  TerrainDev-Titulo-v29e-lan.w3x
5b2561099b6391c896a32a11e655fa2222b58da69d33efadc20c825f6d08e017  TerrainDev-Titulo-v29e-jugadores.w3x
2b804360c3bde20e59656c0a7ab3ab427786bc523b2260488644251bdce75bf3  TerrainDev-Titulo-v29e-jugadores-registro.w3x
SUMS
(cd fuentes/v29f && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v29f distintas"; exit 1; }
(cd fuentes/v29e && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v29e distintas"; exit 1; }
for f in war3map.w3u war3map.w3a war3map.w3b war3map.imp; do
  $W extract TerrainDev-Titulo-v29e.w3x "$f" -o $P/base/$f > /dev/null || exit 1
  for v in v29e-intro-original v29e-prueba v29e-lan v29e-jugadores v29e-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
B0=$P/base
python3 -I scripts/objetos_v29f.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v29f.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u2 $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3u w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
for d in r1 r2; do
  ffmpeg -v error -y -i fuentes/v29e/YetixGemi.mp3 -ac 1 -ar 22050 -c:a pcm_s16le -bitexact -map_metadata -1 -fflags +bitexact \
    $P/$d/YtxGemi.wav || exit 1
done
cmp -s $P/r1/YtxGemi.wav $P/r2/YtxGemi.wav || { echo "YtxGemi.wav distinto en dos pasadas"; exit 1; }
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a war3map.w3b $P/w3b >> $P/lista.tsv
printf '%s\t%s\n' 'war3mapImported\YtxSenda.mdx' fuentes/v29f/IcePath.mdx >> $P/lista.tsv
printf '%s\t%s\n' 'war3mapImported\YtxGemi.wav' $P/r1/YtxGemi.wav >> $P/lista.tsv
cut -f1 $P/lista.tsv | tail -n +4 > $P/nuevos.txt
python3 -I - $B0/war3map.imp $P/imp $P/nuevos.txt <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = open(sys.argv[3]).read().split('\n')[:-1]
assert len(nuevos) == len(set(nuevos)) == 2, len(nuevos)
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
print('imp +%d' % len(nuevos))
PYEOF
printf '%s\t%s\n' war3map.imp $P/imp >> $P/lista.tsv
for par in "v29e v29f" "v29e-intro-original v29f-intro-original" "v29e-prueba v29f-prueba" "v29e-lan v29f-lan" \
           "v29e-jugadores v29f-jugadores" "v29e-jugadores-registro v29f-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29f.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v29f.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
nuevos=set(open('$P/nuevos.txt').read().split('\n')[:-1])
assert dif=={'war3map.j','war3map.w3u','war3map.w3a','war3map.w3b','war3map.imp'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a, w3b, imp;', len(nuevos), 'nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v29f-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v29f-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v29f-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v29f-lan/map.cfg
mkdir -p $P/jrx v29f-4j; $W mpq extract-all TerrainDev-Titulo-v29f-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v29f-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29f-4j/map.cfg
[ "$(diff $P/4j.cfg v29f-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v29f-4j/map.cfg
mkdir -p v29f-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29f-2j/map.cfg
[ "$(diff $P/4j.cfg v29f-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v29f-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29f-4jb/map.cfg
[ "$(diff $P/4j.cfg v29f-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v29f v29f-intro-original v29f-prueba v29f-jugadores v29f-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
