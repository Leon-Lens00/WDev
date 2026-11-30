#!/bin/bash
# v24b (25/11/2026), sobre v24a: retratos de D.O.N (retrato_fijo_v24b.cjs, objetos_v24b.py), iconos de técnicas con su
# texto (zona_habilidad_v24b.cjs, v24b.py), logo al centro y sin Start ni Modos; variante -intro-original.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v24b-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v24a.w3x
echo "6d27e3e511abb5ce15a8e7e8a08837aeebce69be94055067eae84c03c9500842  $B" | sha256sum -c --quiet || exit 1
(cd fuentes/v24b && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v24b distintas"; exit 1; }
$W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j v24a/war3map.j || { echo "la base no coincide con v24a/war3map.j"; exit 1; }
for f in war3map.w3u war3map.w3a war3map.imp; do $W extract $B $f -o $P/$f > /dev/null || exit 1; done
# Modelos dos veces: tienen que salir iguales.
for d in r1 r2; do
  node scripts/retrato_fijo_v24b.cjs fuentes/v24b $P/$d > $P/$d.log || exit 1
  node scripts/zona_habilidad_v24b.cjs fuentes/v24b/HeroHitCell-v24a.mdx $P/$d/HeroHitHab.mdx >> $P/$d.log || exit 1
  (cd $P/$d && sha256sum *.mdx) > $P/$d.sum
done
cmp -s $P/r1.sum $P/r2.sum || { echo "los modelos no salen iguales dos veces"; exit 1; }
[ $(grep -c . $P/r1.sum) = 8 ] || { echo "faltan modelos"; exit 1; }
mkdir -p v24b; cp $P/r1/retratos.json v24b/retratos-v24b.json
python3 -I scripts/objetos_v24b.py $P/war3map.w3u $P/w3u-nuevo || exit 1
python3 -I scripts/objetos_v24b.py $P/war3map.w3u $P/w3u-dos > /dev/null && cmp -s $P/w3u-nuevo $P/w3u-dos || { echo "w3u distinto en dos pasadas"; exit 1; }
NUEVOS="RetratoGoku RetratoFreezer RetratoTrunks RetratoNaruto RetratoKurama RetratoVegeta RetratoVegito HeroHitHab"
python3 -I - $P/war3map.imp $P/imp-nuevo $NUEVOS <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = [f'war3mapImported\\{x}.mdx' for x in sys.argv[3:]]
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
PYEOF
: > $P/lista.tsv
printf '%s\t%s\n' war3map.imp $P/imp-nuevo war3map.w3u $P/w3u-nuevo >> $P/lista.tsv
for x in $NUEVOS; do printf '%s\t%s\n' "war3mapImported\\$x.mdx" $P/r1/$x.mdx >> $P/lista.tsv; done
grep -a '^war3mapImported' $P/lista.tsv | cut -f1 > $P/nuevos-esperados.txt
for par in "v24b normal" "v24b-intro-original original"; do
  set -- $par; N=$1; m=$2
  O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v24b.py v24a/war3map.j $P/war3map.w3a $N/war3map.j $a || exit 1
  python3 -I scripts/v24b.py v24a/war3map.j $P/war3map.w3a $P/dos.j $a > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción distinta de $n"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json $P/nuevos-esperados.txt <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
esperados = sorted(open(sys.argv[2]).read().split('\n')[:-1])
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.imp', 'war3map.w3u'}, difieren
assert sorted(d['OnlyInB']) == esperados, set(d['OnlyInB']) ^ set(esperados)
assert d['OnlyInA'] == [], d['OnlyInA']
print('difieren', len(difieren), *difieren, '; nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v24b v24b-intro-original; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
