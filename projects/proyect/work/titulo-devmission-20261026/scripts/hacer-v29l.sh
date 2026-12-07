#!/bin/bash
# v29l (01/12/2026), sobre v29k: Shinigami (celda 8, técnicas 160-166) con sus modelos (modelos_v29l.py,
# prision_v29l.cjs, retrato_v29l.cjs), objetos (objetos_v29l.py), rayo de cadenas (relampago_v29l.py) y técnicas
# (v29l.py). Desde v29l el nombre y la descripción del mapa llevan la versión (nombre_version.py, pedido de Leon).
#
# Sólo 2 mapas (normal y -prueba) desde v29h; cómo rehacer las demás variantes: cabecera de hacer-v29g.sh (partir de
# las de v29f y aplicar en orden v29g.py … v29l.py, más los objetos, modelos e imports de este script).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29l-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
PARES=${PARES:-"v29k v29l|v29k-prueba v29l-prueba"}
sha256sum -c --quiet <<SUMS || exit 1
3bba297f7f8f8f04ab407307340d7d8cf3d49006697acd30b163ae8e95135038  TerrainDev-Titulo-v29k.w3x
bef43243469e3d3f1fb7c7fadda09c0b5187a993a45753857484b65487cd4bfa  TerrainDev-Titulo-v29k-prueba.w3x
SUMS
(cd fuentes/shinigami && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes del Shinigami distintas"; exit 1; }
for f in war3map.w3u war3map.w3a war3map.w3b war3map.imp war3map.wts 'Splats\LightningData.slk' 'UI\HealthBarsHorizontal\HealthIconSoldado.mdx'; do
  s=${f##*\\}
  $W extract TerrainDev-Titulo-v29k.w3x "$f" -o $P/base/$s > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v29k-prueba.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$s || { echo "prueba: $f distinto"; exit 1; }
done
B0=$P/base
python3 -I scripts/objetos_v29l.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v29l.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u2 $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3u w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
python3 -I scripts/relampago_v29l.py $B0/LightningData.slk $P/slk || exit 1
for d in r1 r2; do
  G=$P/$d/gen; mkdir -p $G $P/$d/out
  node scripts/prision_v29l.cjs fuentes/shinigami/ChainPrison.mdx $G/ShiPrision.mdx >> $P/$d.log || exit 1
  node scripts/retrato_v29l.cjs $G RetratoShinigami > /dev/null 2>&1 || exit 1
  node scripts/mvp_frente.cjs fuentes/shinigami/Hero_Shinigami.mdx $G/mvp1.mdx > /dev/null || exit 1
  node scripts/mvp_limpio.cjs $G/mvp1.mdx $G/MvpFrenteShinigami.mdx >> $P/$d.log || exit 1
  python3 -I scripts/modelos_v29l.py fuentes/shinigami $G $B0 $P/$d/out >> $P/$d.log || exit 1
done
cat $P/r1.log
MOD="ShiShinigami.mdx ShiSegador.mdx ShiGarra.mdx ShiPrision.mdx RetratoShinigami.mdx MvpFrenteShinigami.mdx"
for f in $MOD HealthIconShinigami.mdx; do cmp -s $P/r1/out/$f $P/r2/out/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a war3map.w3b $P/w3b 'Splats\LightningData.slk' $P/slk >> $P/lista.tsv
for f in $MOD; do printf '%s\t%s\n' "war3mapImported\\$f" $P/r1/out/$f >> $P/lista.tsv; done
printf '%s\t%s\n' 'UI\HealthBarsHorizontal\HealthIconShinigami.mdx' $P/r1/out/HealthIconShinigami.mdx >> $P/lista.tsv
cut -f1 $P/lista.tsv | tail -n +5 > $P/nuevos.txt
python3 -I - $B0/war3map.imp $P/imp $P/nuevos.txt <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = open(sys.argv[3]).read().split('\n')[:-1]
assert len(nuevos) == len(set(nuevos)) == 7, len(nuevos)
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
print('imp +%d' % len(nuevos))
PYEOF
printf '%s\t%s\n' war3map.imp $P/imp >> $P/lista.tsv
[ "$(wc -l < $P/lista.tsv)" = "$((5 + $(wc -l < $P/nuevos.txt)))" ] || { echo "lista e imp no cuadran"; exit 1; }
IFS='|' read -ra LISTA <<< "$PARES"
for par in "${LISTA[@]}"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29l.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v29l.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  python3 -I scripts/nombre_version.py $B0/war3map.wts $P/$N.wts $N || exit 1
  cp $P/lista.tsv $P/lista-$N.tsv; printf '%s\t%s\n' war3map.wts $P/$N.wts >> $P/lista-$N.tsv
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista-$N.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción distinta de $n"; exit 1; }
  done < $P/lista-$N.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
nuevos={l.strip() for l in open('$P/nuevos.txt')}
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.w3u','war3map.w3a','war3map.w3b','war3map.imp','war3map.wts','Splats\\\\LightningData.slk'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a, w3b, imp, wts, slk;', len(nuevos), 'nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
  WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
  cp $O $WOE/DevMission-$N.w3x && cmp $O $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
