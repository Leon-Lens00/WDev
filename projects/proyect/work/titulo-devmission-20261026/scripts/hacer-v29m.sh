#!/bin/bash
# v29m (01/12/2026), sobre v29l: Shinigami rehecho (Q en abanico, almas que se gastan, almas azules, W de 1500 con
# cadenas de 2 en 2, E con 2 Segadores, R de 10 s con empalamientos y mano demoníaca). Modelos nuevos de Judash137
# (fuentes/shinigami-v29m: Chain Impale, Demon Hand) con modelos_v29m.cjs; prisión rehecha a 0,45 de alto
# (prision_v29l.cjs); objetos (objetos_v29m.py) y técnicas (v29m.py). Nombre y descripción con la versión.
#
# Sólo 2 mapas (normal y -prueba); cómo rehacer las demás variantes: cabecera de hacer-v29g.sh (partir de las de v29f
# y aplicar en orden v29g.py … v29m.py, más los objetos, modelos e imports de cada hacer-vNN.sh).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29m-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
PARES=${PARES:-"v29l v29m|v29l-prueba v29m-prueba"}
sha256sum -c --quiet <<SUMS || exit 1
64be53791d1a6f87939da256859f75c06a3b7d2ff0f8360bd958025bc168dc87  TerrainDev-Titulo-v29l.w3x
59ee1d83bb7c9c1f8d925e4570d89553a46018cd384d6e4edd375aa1ef860a3f  TerrainDev-Titulo-v29l-prueba.w3x
SUMS
(cd fuentes/shinigami && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes del Shinigami distintas"; exit 1; }
(cd fuentes/shinigami-v29m && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes v29m del Shinigami distintas"; exit 1; }
for f in war3map.w3u war3map.w3a war3map.imp; do
  $W extract TerrainDev-Titulo-v29l.w3x "$f" -o $P/base/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v29l-prueba.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$f || { echo "prueba: $f distinto"; exit 1; }
done
B0=$P/base
python3 -I scripts/objetos_v29m.py $B0/war3map.w3u $B0/war3map.w3a $P/w3u $P/w3a || exit 1
python3 -I scripts/objetos_v29m.py $B0/war3map.w3u $B0/war3map.w3a $P/w3u2 $P/w3a2 > /dev/null || exit 1
for f in w3u w3a; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
for d in r1 r2; do
  mkdir -p $P/$d/out
  node scripts/modelos_v29m.cjs fuentes/shinigami-v29m $P/$d/out >> $P/$d.log || exit 1
  node scripts/prision_v29l.cjs fuentes/shinigami/ChainPrison.mdx $P/$d/out/ShiPrision.mdx 0.45 >> $P/$d.log || exit 1
done
cat $P/r1.log
MOD="ShiManoDemonio.mdx ShiImpale.mdx ShiPrision.mdx"
for f in $MOD; do cmp -s $P/r1/out/$f $P/r2/out/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a >> $P/lista.tsv
for f in $MOD; do printf '%s\t%s\n' "war3mapImported\\$f" $P/r1/out/$f >> $P/lista.tsv; done
printf 'war3mapImported\\ShiManoDemonio.mdx\nwar3mapImported\\ShiImpale.mdx\n' > $P/nuevos.txt
python3 -I - $B0/war3map.imp $P/imp $P/nuevos.txt <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
assert b'war3mapImported\\ShiPrision.mdx\0' in b
nuevos = open(sys.argv[3]).read().split('\n')[:-1]
assert len(nuevos) == len(set(nuevos)) == 2, len(nuevos)
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
print('imp +%d' % len(nuevos))
PYEOF
printf '%s\t%s\n' war3map.imp $P/imp >> $P/lista.tsv
[ "$(wc -l < $P/lista.tsv)" = "6" ] || { echo "lista e imp no cuadran"; exit 1; }
IFS='|' read -ra LISTA <<< "$PARES"
for par in "${LISTA[@]}"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29m.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v29m.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W extract $B war3map.wts -o $P/$Bv.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/$Bv.wts $P/$N.wts $N || exit 1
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
assert dif=={'war3map.j','war3map.w3u','war3map.w3a','war3map.imp','war3map.wts','war3mapImported\\\\ShiPrision.mdx'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a, imp, wts y ShiPrision;', len(nuevos), 'nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
  WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
  cp $O $WOE/DevMission-$N.w3x && cmp $O $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
