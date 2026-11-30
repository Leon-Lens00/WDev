#!/bin/bash
# v27g (28/11/2026), sobre v27f: Ivan elegible en la celda 2 (v27g.py, objetos_v27g.py), con retrato
# (retrato_ivan_v27g.cjs), frente del MVP (mvp_frente.cjs + mvp_limpio.cjs) e icono de barra (HealthIconTauren con
# BTNHeroBloodElfPrince). Seis variantes; LAN y 4 rehacen map.cfg. Sin auto4b.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27g-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
0c8cd59a8384129c90b2a01ab8f26bd64b7cd8ad209993ba6287876714bce0f6  TerrainDev-Titulo-v27f.w3x
a136da76e421baebd610c1827360d111af293d9033180429dda2265ac23a7102  TerrainDev-Titulo-v27f-intro-original.w3x
4e0b407c59e46a50d1a6ab98f6da02e51336128bfbc179711cbeed87a9fdea74  TerrainDev-Titulo-v27f-prueba.w3x
afecfdcab9f8292406d6b3bc119253a63a4160e7e86a9aafcf514ae2edc18593  TerrainDev-Titulo-v27f-lan.w3x
e5e1915b3a01facf02c60ffc6b6f5718ea9dc3c1f6f5d6af9b577fce3d46adda  TerrainDev-Titulo-v27f-jugadores.w3x
7d1d8b7250067f4a7c1f8a392861cff76ad3a54a959997d4fafb933ccd817afe  TerrainDev-Titulo-v27f-jugadores-registro.w3x
SUMS
(cd fuentes/v27g && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v27g distintas"; exit 1; }
# Objetos e imports: iguales en las seis bases; se hacen una vez.
for f in war3map.w3u war3map.w3a war3map.w3b war3map.imp 'UI\HealthBarsHorizontal\HealthIconTauren.mdx'; do
  n=$(echo "$f" | tr '\\' '_')
  $W extract TerrainDev-Titulo-v27f.w3x "$f" -o $P/$n > /dev/null || exit 1
  for v in v27f-intro-original v27f-prueba v27f-lan v27f-jugadores v27f-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$n || { echo "$v: $f distinto"; exit 1; }
  done
done
# Modelos dos veces: tienen que salir iguales.
for d in r1 r2; do
  node scripts/retrato_ivan_v27g.cjs fuentes/v27g $P/$d > $P/$d.log || exit 1
  node scripts/mvp_frente.cjs fuentes/v27g/Kael.mdx $P/$d/mvp1.mdx >> $P/$d.log || exit 1
  node scripts/mvp_limpio.cjs $P/$d/mvp1.mdx $P/$d/MvpFrenteIvan.mdx >> $P/$d.log || exit 1
  rm -f -- $P/$d/mvp1.mdx
  (cd $P/$d && sha256sum RetratoIvan.mdx MvpFrenteIvan.mdx) > $P/$d.sum
done
cmp -s $P/r1.sum $P/r2.sum || { echo "los modelos no salen iguales dos veces"; exit 1; }
python3 -I - $P/UI_HealthBarsHorizontal_HealthIconTauren.mdx $P/r1/HealthIconIvan.mdx <<'PYEOF' || exit 1
import sys
b = open(sys.argv[1], 'rb').read()
viejo = b'ReplaceableTextures\\CommandButtons\\BTNTauren.blp'
assert b.count(viejo) == 1
i = b.index(viejo)
nuevo = b[:i] + b'ReplaceableTextures\\CommandButtons\\BTNHeroBloodElfPrince.blp'.ljust(260, b'\0') + b[i + 260:]
assert len(nuevo) == len(b)
open(sys.argv[2], 'wb').write(nuevo)
PYEOF
python3 -I scripts/objetos_v27g.py $P/war3map.w3u $P/war3map.w3a $P/war3map.w3b $P/w3u $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v27g.py $P/war3map.w3u $P/war3map.w3a $P/war3map.w3b $P/w3u2 $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3u w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
python3 -I - $P/war3map.imp $P/imp <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = ['war3mapImported\\RetratoIvan.mdx', 'war3mapImported\\MvpFrenteIvan.mdx',
          'UI\\HealthBarsHorizontal\\HealthIconIvan.mdx']
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
PYEOF
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a war3map.w3b $P/w3b war3map.imp $P/imp >> $P/lista.tsv
printf '%s\t%s\n' 'war3mapImported\RetratoIvan.mdx' $P/r1/RetratoIvan.mdx 'war3mapImported\MvpFrenteIvan.mdx' $P/r1/MvpFrenteIvan.mdx >> $P/lista.tsv
printf '%s\t%s\n' 'UI\HealthBarsHorizontal\HealthIconIvan.mdx' $P/r1/HealthIconIvan.mdx >> $P/lista.tsv
for par in "v27f v27g" "v27f-intro-original v27g-intro-original" "v27f-prueba v27g-prueba" "v27f-lan v27g-lan" \
           "v27f-jugadores v27g-jugadores" "v27f-jugadores-registro v27g-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27g.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27g.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
nuevos={'war3mapImported\\\\RetratoIvan.mdx','war3mapImported\\\\MvpFrenteIvan.mdx','UI\\\\HealthBarsHorizontal\\\\HealthIconIvan.mdx'}
assert dif=={'war3map.j','war3map.w3u','war3map.w3a','war3map.w3b','war3map.imp'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a, w3b, imp; 3 nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27g-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27g-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27g-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27g-lan/map.cfg
mkdir -p $P/jrx v27g-4j; $W mpq extract-all TerrainDev-Titulo-v27g-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27g-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27g-4j/map.cfg
[ "$(diff $P/4j.cfg v27g-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27g-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27g v27g-intro-original v27g-prueba v27g-jugadores v27g-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
