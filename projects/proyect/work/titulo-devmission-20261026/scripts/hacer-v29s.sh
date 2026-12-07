#!/bin/bash
# v29s (01/12/2026), sobre v29r: Lob con efectos de sangre (orbes rojos del Frenesí, Hemorrhage en los que sangran,
# gotas en la Q, E Nubes de sangre, R Luna de sangre en 1750 con estampidas, misiles, nubes gigantes, sello y base del
# huevo en rojo). Cambian j (v29s.py), w3u/w3a/w3b (objetos_v29s.py), imp y 8 modelos (modelos_v29s.py) y wts.
#
# Sólo 2 mapas (normal y -prueba); cómo rehacer las demás variantes: cabecera de hacer-v29g.sh.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29s-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
PARES=${PARES:-"v29r v29s|v29r-prueba v29s-prueba"}
sha256sum -c --quiet <<SUMS || exit 1
7f87c4331dca8aac8ad672c8a17eddbbc2bf390c955deeb37db6dc9a0666f911  TerrainDev-Titulo-v29r.w3x
65ce8f8d021c1eb6c3344a5189e5904ebbc2590c582b13f4cd3db513f513f906  TerrainDev-Titulo-v29r-prueba.w3x
SUMS
(cd fuentes/v29s && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v29s distintas"; exit 1; }
for f in war3map.w3u war3map.w3a war3map.w3b war3map.imp; do
  $W extract TerrainDev-Titulo-v29r.w3x "$f" -o $P/base/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v29r-prueba.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$f || { echo "prueba: $f distinto"; exit 1; }
done
B0=$P/base
python3 -I scripts/objetos_v29s.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v29s.py $B0/war3map.w3u $B0/war3map.w3a $B0/war3map.w3b $P/w3u2 $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3u w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
python3 -I scripts/modelos_v29s.py fuentes/v29s $P/m1 || exit 1
python3 -I scripts/modelos_v29s.py fuentes/v29s $P/m2 > /dev/null || exit 1
MOD="LobHemorragia LobExplosion LobUDeath LobNube LobGota LobMisil LobSuelo LobOrbe"
for m in $MOD; do cmp -s $P/m1/$m.mdx $P/m2/$m.mdx || { echo "$m distinto en dos pasadas"; exit 1; }; done
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a war3map.w3b $P/w3b > $P/lista.tsv
for m in $MOD; do printf '%s\t%s\n' "war3mapImported\\$m.mdx" $P/m1/$m.mdx >> $P/lista.tsv; done
cut -f1 $P/lista.tsv | tail -n +4 > $P/nuevos.txt
python3 -I - $B0/war3map.imp $P/imp $P/nuevos.txt <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = open(sys.argv[3]).read().split('\n')[:-1]
assert len(nuevos) == len(set(nuevos)) == 8, len(nuevos)
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
print('imp +%d' % len(nuevos))
PYEOF
printf '%s\t%s\n' war3map.imp $P/imp >> $P/lista.tsv
[ "$(wc -l < $P/lista.tsv)" = "$((4 + $(wc -l < $P/nuevos.txt)))" ] || { echo "lista e imp no cuadran"; exit 1; }
IFS='|' read -ra LISTA <<< "$PARES"
for par in "${LISTA[@]}"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29s.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v29s.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
nuevos=set(open('$P/nuevos.txt').read().split('\n')[:-1])
assert dif=={'war3map.j','war3map.w3u','war3map.w3a','war3map.w3b','war3map.imp','war3map.wts'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a, w3b, imp, wts;', len(nuevos), 'nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
  WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
  cp $O $WOE/DevMission-$N.w3x && cmp $O $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
