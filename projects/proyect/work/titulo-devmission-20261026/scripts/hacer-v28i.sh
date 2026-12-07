#!/bin/bash
# v28i (30/11/2026), sobre v28h: rayo del cielo de los espíritus ancho y alto (rayo SRAW nuevo en
# Splats\LightningData.slk, v28i.py). Sin imports nuevos (el slk ya existe).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28i-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
3bc4ab4775823b3fe6eabc2a5797175fb9afb3cf19ec48c0f946f3864e508ef5  TerrainDev-Titulo-v28h.w3x
0215e74053cd8472469b53b28d2cec9ce077c780a512225af20e349590c5e33c  TerrainDev-Titulo-v28h-intro-original.w3x
017a340b22e436fd464ad5b6864b21e94b6bdb0b5fe97e2f018ad358d6147b77  TerrainDev-Titulo-v28h-prueba.w3x
ed7044ef14960530e826830fe8fbb9fec9d4e72eb63c6ca1995c4992847db4dc  TerrainDev-Titulo-v28h-lan.w3x
a67923f2a350f7b353358f6ca1bc6d6d634831885f80dea54951186d1f6d2436  TerrainDev-Titulo-v28h-jugadores.w3x
60f03a657284959d5c6339c253b25792332a6a95070a6e0f313ba944d166402a  TerrainDev-Titulo-v28h-jugadores-registro.w3x
SUMS
# Rayos: Splats\LightningData.slk igual en las seis bases; se añade SRAW (fila 27) una vez.
f='Splats\LightningData.slk'
$W extract TerrainDev-Titulo-v28h.w3x "$f" -o $P/slk0 > /dev/null || exit 1
for v in v28h-intro-original v28h-prueba v28h-lan v28h-jugadores v28h-jugadores-registro; do
  $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/slk0 || { echo "$v: $f distinto"; exit 1; }
done
python3 -I - $P/slk0 $P/slk <<'PYEOF' || exit 1
import sys
t = open(sys.argv[1], 'rb').read().decode('latin-1')
assert t.count('B;Y26;X14;D0\r\n') == 1 and '"SRAY"' in t and '"SRAW"' not in t and t.endswith('E\r\n') and 'Y27' not in t
# Como SRAY (DrainManaLightning.blp de DotA) pero ancho 110 (SRAY 40) y segmentos de 80.
fila = ['C;X1;Y27;K"SRAW"', 'C;X2;K"SunRayWide"', 'C;X3;K"war3mapImported"', 'C;X4;K"DrainManaLightning.blp"',
        'C;X5;K80', 'C;X6;K110', 'C;X7;K255', 'C;X8;K255', 'C;X9;K255', 'C;X10;K255', 'C;X11;K0.01', 'C;X12;K-0.8',
        'C;X13;K2', 'C;X14;K1']
t = t.replace('B;Y26;X14;D0', 'B;Y27;X14;D0')[:-len('E\r\n')] + '\r\n'.join(fila) + '\r\nE\r\n'
open(sys.argv[2], 'wb').write(t.encode('latin-1'))
PYEOF
: > $P/lista.tsv
printf '%s\t%s\n' "$f" $P/slk >> $P/lista.tsv
for par in "v28h v28i" "v28h-intro-original v28i-intro-original" "v28h-prueba v28i-prueba" "v28h-lan v28i-lan" \
           "v28h-jugadores v28i-jugadores" "v28h-jugadores-registro v28i-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28i.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28i.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','Splats\\\\LightningData.slk'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, LightningData.slk')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28i-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28i-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28i-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28i-lan/map.cfg
mkdir -p $P/jrx v28i-4j; $W mpq extract-all TerrainDev-Titulo-v28i-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28i-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28i-4j/map.cfg
[ "$(diff $P/4j.cfg v28i-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28i-4j/map.cfg
mkdir -p v28i-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28i-2j/map.cfg
[ "$(diff $P/4j.cfg v28i-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28i-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28i-4jb/map.cfg
[ "$(diff $P/4j.cfg v28i-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28i v28i-intro-original v28i-prueba v28i-jugadores v28i-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
