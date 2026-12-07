#!/bin/bash
# v28x (01/12/2026), sobre v28w: el Soldado de Toy Soldiers en la celda 5 (v28x.py); objetos hSld, dps5, hMfS, hbiS,
# piezas hSk*, puentes ASq1-ASq4, icono DT5S y cartas DS40-DS45 (objetos_v28x.py); Marine, efectos y retrato de Toys
# (fuentes/v28x, copia de puntos/toys156-terreno; retrato_soldado_v28x.cjs, modelos_v28x.py, mvp_frente/mvp_limpio) y
# sonidos de Toys a WAV 22050 mono (el 3D de 1.27b los pide así; el del avión recortado a 5 s).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28x-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
bce264dcd160a2220e31188a697d7159de5868bfca532356a5cbb89c97d85612  TerrainDev-Titulo-v28w.w3x
af11ec01322ec320c326114b024608f235b7b97b9a6a22594a4e894a992969bf  TerrainDev-Titulo-v28w-intro-original.w3x
97be33c5fe384bbc41c22c33f79d8bc7e81ab5911c23471950355ed06986a23d  TerrainDev-Titulo-v28w-prueba.w3x
11d9e9dfcaa95f7746f1da953218ea58f54759391e1ea72a9eba29c10026b285  TerrainDev-Titulo-v28w-lan.w3x
8f14ce4ea3f923828009188d6a8d2e2b4bfd1950ffe6b21d7376713c86a08026  TerrainDev-Titulo-v28w-jugadores.w3x
0a38c0b170e367f0c7741ca45ff671c94ae3a6b9fd455b3a9a9f1c129829f838  TerrainDev-Titulo-v28w-jugadores-registro.w3x
SUMS
(cd fuentes/v28x && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v28x distintas"; exit 1; }
# Objetos, imp y barra del Invoker: iguales en las seis bases; se hacen una vez.
for f in war3map.w3u war3map.w3a war3map.w3b war3map.imp 'UI\HealthBarsHorizontal\HealthIconInvoker.mdx'; do
  s=${f##*\\}
  $W extract TerrainDev-Titulo-v28w.w3x "$f" -o $P/base/$s > /dev/null || exit 1
  for v in v28w-intro-original v28w-prueba v28w-lan v28w-jugadores v28w-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$s || { echo "$v: $f distinto"; exit 1; }
  done
done
B0=$P/base
python3 -I scripts/objetos_v28x.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v28x.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u2 $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3u w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
SON="Whistle:SldSilbido Flyby:SldAvion explosion_L:SldExplota explosion1:SldExplota2 turret:SldTorreta pills:SldPastillas sticky:SldPega"
for d in r1 r2; do
  mkdir -p $P/$d/ret
  node scripts/retrato_soldado_v28x.cjs fuentes/v28x $P/$d/ret > /dev/null || exit 1
  python3 -I scripts/modelos_v28x.py fuentes/v28x $B0 $P/$d/ret $P/$d > $P/$d.log || exit 1
  node scripts/mvp_frente.cjs $P/$d/SldMarine.mdx $P/$d/mvp1.mdx > /dev/null || exit 1
  node scripts/mvp_limpio.cjs $P/$d/mvp1.mdx $P/$d/MvpFrenteSoldado.mdx >> $P/$d.log || exit 1
  for par in $SON; do
    o=${par%%:*}; n=${par##*:}; x=""
    [ $o = Flyby ] && x="-t 5 -af afade=t=out:st=4:d=1"
    ffmpeg -v error -y -i fuentes/v28x/$o.mp3 $x -ac 1 -ar 22050 -c:a pcm_s16le -bitexact -map_metadata -1 -fflags +bitexact $P/$d/$n.wav || exit 1
  done
done
cat $P/r1.log
MOD="SldMarine.mdx RetratoSoldado.mdx MvpFrenteSoldado.mdx HealthIconSoldado.mdx SldNade.mdx SldCohete.mdx SldMarca.mdx SldTorreta.mdx SldBala.mdx SldExpSuelo.mdx SldExpSuelo2.mdx SldExpAire.mdx SldDestello.mdx SldFogonazo.mdx"
WAV="SldSilbido.wav SldAvion.wav SldExplota.wav SldExplota2.wav SldTorreta.wav SldPastillas.wav SldPega.wav"
for f in $MOD $WAV; do cmp -s $P/r1/$f $P/r2/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
export MOD WAV
python3 -I - $B0/war3map.imp $P/imp $P/nuevos.txt <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
import os
mod, wav = os.environ['MOD'].split(), os.environ['WAV'].split()
nuevos = ['war3mapImported\\' + f for f in mod if f != 'HealthIconSoldado.mdx'] + ['war3mapImported\\' + f for f in wav]
nuevos += ['war3mapImported\\SldRanger.blp', 'war3mapImported\\BTNSoldado.blp', 'war3mapImported\\BTNgrenadesticky.blp']
nuevos.append('UI\\HealthBarsHorizontal\\HealthIconSoldado.mdx')
open(sys.argv[3], 'w').write('\n'.join(nuevos) + '\n')
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
PYEOF
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a war3map.w3b $P/w3b war3map.imp $P/imp >> $P/lista.tsv
for f in $MOD $WAV; do
  [ $f = HealthIconSoldado.mdx ] && continue
  printf '%s\t%s\n' "war3mapImported\\$f" $P/r1/$f >> $P/lista.tsv
done
printf '%s\t%s\n' 'war3mapImported\SldRanger.blp' fuentes/v28x/US_Ranger.blp 'war3mapImported\BTNSoldado.blp' fuentes/v28x/BTNSoldado.blp \
  'war3mapImported\BTNgrenadesticky.blp' fuentes/v28x/BTNgrenadesticky.blp >> $P/lista.tsv
printf '%s\t%s\n' 'UI\HealthBarsHorizontal\HealthIconSoldado.mdx' $P/r1/HealthIconSoldado.mdx >> $P/lista.tsv
[ "$(wc -l < $P/lista.tsv)" = "$((4 + $(wc -l < $P/nuevos.txt)))" ] || { echo "lista e imp no cuadran"; exit 1; }
for par in "v28w v28x" "v28w-intro-original v28x-intro-original" "v28w-prueba v28x-prueba" "v28w-lan v28x-lan" \
           "v28w-jugadores v28x-jugadores" "v28w-jugadores-registro v28x-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28x.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28x.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
nuevos=set(open('$P/nuevos.txt').read().split())
assert dif=={'war3map.j','war3map.w3u','war3map.w3a','war3map.w3b','war3map.imp'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a, w3b, imp;', len(nuevos), 'nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28x-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28x-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28x-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28x-lan/map.cfg
mkdir -p $P/jrx v28x-4j; $W mpq extract-all TerrainDev-Titulo-v28x-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28x-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28x-4j/map.cfg
[ "$(diff $P/4j.cfg v28x-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28x-4j/map.cfg
mkdir -p v28x-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28x-2j/map.cfg
[ "$(diff $P/4j.cfg v28x-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28x-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28x-4jb/map.cfg
[ "$(diff $P/4j.cfg v28x-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28x v28x-intro-original v28x-prueba v28x-jugadores v28x-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
