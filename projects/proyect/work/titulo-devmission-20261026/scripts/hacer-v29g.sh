#!/bin/bash
# v29g (01/12/2026), sobre v29f: ajustes de Yetix (v29g.py), descripciones (objetos_v29g.py) y voces de Yetix más altas
# (YtxKcharte.wav +12 dB y YtxGemi.wav +8 dB con limitador, mismos nombres).
#
# Desde v29g sólo se construyen 2 mapas (Leon, 01/12): el normal y el -prueba. Cómo rehacer las demás variantes
# (intro-original, lan, jugadores, jugadores-registro) cuando hagan falta: su último mapa es el de v29f
# (TerrainDev-Titulo-v29f-<variante>.w3x, j en v29f-<variante>/war3map.j). Aplicar en orden los parches de versión
# (v29g.py, v29h.py...) a ese j, cada uno sobre la salida del anterior, y empaquetar con los mismos miembros que la
# normal (lista.tsv). Basta añadir "v29f-<variante> v29g-<variante>" a PARES; para lan y jugadores-registro, copiar
# también el bloque de map.cfg de hacer-v29f.sh. Los parches no dependen de la variante: lo propio de la -prueba se
# decide dentro (función Reg presente).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29g-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
PARES=${PARES:-"v29f v29g|v29f-prueba v29g-prueba"}
sha256sum -c --quiet <<SUMS || exit 1
a941367dc5edc09d7981f731395920a61236355ee47a32b99b98dad1fb7d0fe6  TerrainDev-Titulo-v29f.w3x
82530dc7299571d1398eea6192f9beb66be59dddabd13adb295c2e658a7c2fbb  TerrainDev-Titulo-v29f-prueba.w3x
SUMS
(cd fuentes/v29e && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v29e distintas"; exit 1; }
$W extract TerrainDev-Titulo-v29f.w3x war3map.w3a -o $P/base/w3a > /dev/null || exit 1
$W extract TerrainDev-Titulo-v29f-prueba.w3x war3map.w3a -o $P/otro > /dev/null && cmp -s $P/otro $P/base/w3a || { echo "prueba: w3a distinto"; exit 1; }
python3 -I scripts/objetos_v29g.py $P/base/w3a $P/w3a || exit 1
python3 -I scripts/objetos_v29g.py $P/base/w3a $P/w3a2 > /dev/null && cmp -s $P/w3a $P/w3a2 || { echo "w3a distinto en dos pasadas"; exit 1; }
for d in r1 r2; do
  ffmpeg -v error -y -i fuentes/v29e/Kcharte.mp3 -af "volume=12dB,alimiter=limit=0.94:attack=5:release=60:level=false" \
    -ac 1 -ar 22050 -c:a pcm_s16le -bitexact -map_metadata -1 -fflags +bitexact $P/$d/YtxKcharte.wav || exit 1
  ffmpeg -v error -y -i fuentes/v29e/YetixGemi.mp3 -af "volume=8dB,alimiter=limit=0.94:attack=5:release=60:level=false" \
    -ac 1 -ar 22050 -c:a pcm_s16le -bitexact -map_metadata -1 -fflags +bitexact $P/$d/YtxGemi.wav || exit 1
done
for f in YtxKcharte.wav YtxGemi.wav; do cmp -s $P/r1/$f $P/r2/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
printf '%s\t%s\n' war3map.w3a $P/w3a 'war3mapImported\YtxKcharte.wav' $P/r1/YtxKcharte.wav \
  'war3mapImported\YtxGemi.wav' $P/r1/YtxGemi.wav > $P/lista.tsv
IFS='|' read -ra LISTA <<< "$PARES"
for par in "${LISTA[@]}"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29g.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v29g.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.w3a','war3mapImported\\\\YtxKcharte.wav','war3mapImported\\\\YtxGemi.wav'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3a y las 2 voces')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
  WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
  cp $O $WOE/DevMission-$N.w3x && cmp $O $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
