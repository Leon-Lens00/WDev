#!/bin/bash
# v28s (30/11/2026), sobre v28r: el Invoker en la celda 4 (v28s.py); objetos hInv, hCpV, dpv4, hMfV, hbiV, puentes
# AVq1-AVq4, icono DT4V y cartas DL0S-DL0X (objetos_v28s.py); Kael de Ivan con la túnica blanca de DotA, retrato, frente
# del MVP, icono de barra y BTNInvoker (modelos_v28s.py sobre fuentes/v27g, fuentes/v28s y modelos de Ivan del mapa).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28s-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2 $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
fcf336a87744fc3eebbbc48d47198e55ff06fb8c75046696982aa8769a4ea400  TerrainDev-Titulo-v28r.w3x
c107dc375187de4f930a143e45167c394e60f11a598165158f655cf688a45dc8  TerrainDev-Titulo-v28r-intro-original.w3x
027abde7601c459b5c8038c5c484e206834d6e3185364ee5b562bca9231304e5  TerrainDev-Titulo-v28r-prueba.w3x
6b30da7c05aa67621d39b243146c52c2284c897d7a910286635a9fdea6ac5d3f  TerrainDev-Titulo-v28r-lan.w3x
7021f880c08891704d7d08f9b64b739c0ff60c23f0fa7682617af46ef608ce49  TerrainDev-Titulo-v28r-jugadores.w3x
53eb90ff289616a5f9fe32c667473a0e9b119a7637a3976203645bb8c5cf7d56  TerrainDev-Titulo-v28r-jugadores-registro.w3x
SUMS
(cd fuentes/v27g && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v27g distintas"; exit 1; }
(cd fuentes/v28s && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v28s distintas"; exit 1; }
# Objetos, imp y modelos de Ivan: iguales en las seis bases; se hacen una vez.
for f in war3map.w3u war3map.w3a war3map.w3b war3map.imp 'war3mapImported\RetratoIvan.mdx' 'war3mapImported\MvpFrenteIvan.mdx' \
         'UI\HealthBarsHorizontal\HealthIconIvan.mdx'; do
  s=${f##*\\}
  $W extract TerrainDev-Titulo-v28r.w3x "$f" -o $P/base/$s > /dev/null || exit 1
  for v in v28r-intro-original v28r-prueba v28r-lan v28r-jugadores v28r-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$s || { echo "$v: $f distinto"; exit 1; }
  done
done
B0=$P/base
python3 -I scripts/objetos_v28s.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v28s.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u2 $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3u w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
for d in r1 r2; do
  python3 -I scripts/modelos_v28s.py fuentes/v27g fuentes/v28s $B0 $P/$d > $P/$d.log || exit 1
done
cat $P/r1.log
MOD="InvokerKael.mdx InvokerKael_portrait.mdx RetratoInvoker.mdx MvpFrenteInvoker.mdx HealthIconInvoker.mdx BTNInvoker.blp"
for f in $MOD; do cmp -s $P/r1/$f $P/r2/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
python3 -I - $B0/war3map.imp $P/imp <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = ['war3mapImported\\' + f for f in ('InvokerKael.mdx', 'InvokerKael_portrait.mdx', 'InvokerKael.blp',
                                            'RetratoInvoker.mdx', 'MvpFrenteInvoker.mdx', 'BTNInvoker.blp')]
nuevos.append('UI\\HealthBarsHorizontal\\HealthIconInvoker.mdx')
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
PYEOF
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a war3map.w3b $P/w3b war3map.imp $P/imp >> $P/lista.tsv
for f in InvokerKael.mdx InvokerKael_portrait.mdx RetratoInvoker.mdx MvpFrenteInvoker.mdx BTNInvoker.blp; do
  printf '%s\t%s\n' "war3mapImported\\$f" $P/r1/$f >> $P/lista.tsv
done
printf '%s\t%s\n' 'war3mapImported\InvokerKael.blp' fuentes/v28s/InvokerKael.blp >> $P/lista.tsv
printf '%s\t%s\n' 'UI\HealthBarsHorizontal\HealthIconInvoker.mdx' $P/r1/HealthIconInvoker.mdx >> $P/lista.tsv
for par in "v28r v28s" "v28r-intro-original v28s-intro-original" "v28r-prueba v28s-prueba" "v28r-lan v28s-lan" \
           "v28r-jugadores v28s-jugadores" "v28r-jugadores-registro v28s-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28s.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28s.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
nuevos={'war3mapImported\\\\'+f for f in ('InvokerKael.mdx','InvokerKael_portrait.mdx','InvokerKael.blp','RetratoInvoker.mdx','MvpFrenteInvoker.mdx','BTNInvoker.blp')}
nuevos.add('UI\\\\HealthBarsHorizontal\\\\HealthIconInvoker.mdx')
assert dif=={'war3map.j','war3map.w3u','war3map.w3a','war3map.w3b','war3map.imp'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a, w3b, imp; 7 nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28s-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28s-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28s-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28s-lan/map.cfg
mkdir -p $P/jrx v28s-4j; $W mpq extract-all TerrainDev-Titulo-v28s-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28s-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28s-4j/map.cfg
[ "$(diff $P/4j.cfg v28s-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28s-4j/map.cfg
mkdir -p v28s-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28s-2j/map.cfg
[ "$(diff $P/4j.cfg v28s-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28s-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28s-4jb/map.cfg
[ "$(diff $P/4j.cfg v28s-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28s v28s-intro-original v28s-prueba v28s-jugadores v28s-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
