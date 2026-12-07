#!/bin/bash
# v29e (01/12/2026), sobre v29d: Lob (celda 6) y Yetix (celda 7) de Dev Us Dimensional v0.76a (fuentes/v29e, sólo
# leídas) con sus técnicas (v29e.py), objetos (objetos_v29e.py) y modelos (modelos_v29e.py). Yetix: pingüino del juego
# con la escala ×2,25 horneada en el modelo (hornear_escala_v29e.cjs) y usca 1. Retratos con retrato_v29e.cjs.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29e-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
88fdb05377491a48593104c17570a745aa5d182df9523e3df3188f5042bcb6e0  TerrainDev-Titulo-v29d.w3x
1b0db46593924fb57ee3116a16d315d79cad503959f9152c00651d5377b7e921  TerrainDev-Titulo-v29d-intro-original.w3x
a82eaa6280b83f3b20fdac4e16324a66e42235cc7912d67119323d66c215ec1d  TerrainDev-Titulo-v29d-prueba.w3x
ac7a8c20949a3e2f20364d5f18fe769bc337604897ac376f9a2d7b8b68248ead  TerrainDev-Titulo-v29d-lan.w3x
606007d272fe3cb4c846efe83606bbcc0e6573e967218bf750d553762e6254d1  TerrainDev-Titulo-v29d-jugadores.w3x
8e1062ec8130490db703f07bb3247ba2f7923be6197d7010bc21d39937a1ff21  TerrainDev-Titulo-v29d-jugadores-registro.w3x
SUMS
(cd fuentes/v29e && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v29e distintas"; exit 1; }
for f in war3map.w3u war3map.w3a war3map.w3b war3map.imp 'UI\HealthBarsHorizontal\HealthIconSoldado.mdx'; do
  s=${f##*\\}
  $W extract TerrainDev-Titulo-v29d.w3x "$f" -o $P/base/$s > /dev/null || exit 1
  for v in v29d-intro-original v29d-prueba v29d-lan v29d-jugadores v29d-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$s || { echo "$v: $f distinto"; exit 1; }
  done
done
B0=$P/base
python3 -I scripts/objetos_v29e.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v29e.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u2 $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3u w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
for d in r1 r2; do
  G=$P/$d/gen; mkdir -p $G $P/$d/out
  node scripts/hornear_escala_v29e.cjs fuentes/v29e/Penguin.mdx $G/YtxPinguino.mdx 2.25 >> $P/$d.log || exit 1
  node scripts/retrato_v29e.cjs $G RetratoLob > /dev/null 2>&1 || exit 1
  node scripts/retrato_v29e.cjs $G RetratoYetix > /dev/null 2>&1 || exit 1
  node scripts/mvp_frente.cjs fuentes/v29e/Lobo.mdx $G/mvp1l.mdx > /dev/null || exit 1
  node scripts/mvp_limpio.cjs $G/mvp1l.mdx $G/MvpFrenteLob.mdx >> $P/$d.log || exit 1
  node scripts/mvp_frente.cjs $G/YtxPinguino.mdx $G/mvp1y.mdx > /dev/null || exit 1
  node scripts/mvp_limpio.cjs $G/mvp1y.mdx $G/MvpFrenteYetix.mdx >> $P/$d.log || exit 1
  python3 -I scripts/modelos_v29e.py fuentes/v29e $G $B0 $P/$d/out >> $P/$d.log || exit 1
  ffmpeg -v error -y -i fuentes/v29e/Kcharte.mp3 -ac 1 -ar 22050 -c:a pcm_s16le -bitexact -map_metadata -1 -fflags +bitexact \
    $P/$d/out/YtxKcharte.wav || exit 1
done
cat $P/r1.log
MOD="LobLobo.mdx LobGarra.mdx RetratoLob.mdx MvpFrenteLob.mdx YtxPinguino.mdx YtxHielo.mdx YtxLluvia.mdx YtxRayo.mdx RetratoYetix.mdx MvpFrenteYetix.mdx"
HI="HealthIconLob.mdx HealthIconYetix.mdx"
TEX="MidnightGlow flaresimple_bw dust3 ChillGlow shockwavewarp01_bw AzureTail4Faded ChillStar flarecross_bw"
VOZ="LobSlec.mp3 LobUp01.mp3 LobUp02.mp3 YetixUp01.mp3 Yetix02Up.mp3 YetixGemi.mp3"
for f in $MOD $HI YtxKcharte.wav; do cmp -s $P/r1/out/$f $P/r2/out/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
strings $P/r1/out/YtxPinguino.mdx | grep -qi 'Pengo.blp' || { echo "pingüino sin su textura"; exit 1; }
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a war3map.w3b $P/w3b >> $P/lista.tsv
for f in $MOD YtxKcharte.wav; do printf '%s\t%s\n' "war3mapImported\\$f" $P/r1/out/$f >> $P/lista.tsv; done
for f in $HI; do printf '%s\t%s\n' "UI\\HealthBarsHorizontal\\$f" $P/r1/out/$f >> $P/lista.tsv; done
printf '%s\t%s\n' 'war3mapImported\LobLobo.blp' fuentes/v29e/Lobo.blp >> $P/lista.tsv
for t in $TEX; do printf '%s\t%s\n' "war3mapImported\\Ytx$t.blp" fuentes/v29e/$t.blp >> $P/lista.tsv; done
for f in $VOZ; do printf '%s\t%s\n' "war3mapImported\\$f" fuentes/v29e/$f >> $P/lista.tsv; done
cut -f1 $P/lista.tsv | tail -n +4 > $P/nuevos.txt
python3 -I - $B0/war3map.imp $P/imp $P/nuevos.txt <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = open(sys.argv[3]).read().split('\n')[:-1]
assert len(nuevos) == len(set(nuevos)) == 28, len(nuevos)
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
print('imp +%d' % len(nuevos))
PYEOF
printf '%s\t%s\n' war3map.imp $P/imp >> $P/lista.tsv
[ "$(wc -l < $P/lista.tsv)" = "$((4 + $(wc -l < $P/nuevos.txt)))" ] || { echo "lista e imp no cuadran"; exit 1; }
for par in "v29d v29e" "v29d-intro-original v29e-intro-original" "v29d-prueba v29e-prueba" "v29d-lan v29e-lan" \
           "v29d-jugadores v29e-jugadores" "v29d-jugadores-registro v29e-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29e.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v29e.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v29e-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v29e-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v29e-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v29e-lan/map.cfg
mkdir -p $P/jrx v29e-4j; $W mpq extract-all TerrainDev-Titulo-v29e-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v29e-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29e-4j/map.cfg
[ "$(diff $P/4j.cfg v29e-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v29e-4j/map.cfg
mkdir -p v29e-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29e-2j/map.cfg
[ "$(diff $P/4j.cfg v29e-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v29e-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v29e-4jb/map.cfg
[ "$(diff $P/4j.cfg v29e-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v29e v29e-intro-original v29e-prueba v29e-jugadores v29e-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
