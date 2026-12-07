#!/bin/bash
# v28p (30/11/2026), sobre v28o: Raising Heart (Ivan), Plumas ardientes y Renacer (Fénix), escudo de Ivan en dumi,
# panel de selección sin técnicas retiradas y con el nombre sobre el retrato (v28p.py); cartas DL0P-DL0R
# (objetos_v28p.py); modelos de Raising Heart de TwilightsEve-Solo (modelos_v28p.cjs sobre fuentes/v28p).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v28p-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
36411bf7cc3422aa9cf90e172fa0fa2c030a7abcfbca1743a4649b42ed90feee  TerrainDev-Titulo-v28o.w3x
2f28eb02b7885b98dbf5d3c89e56ae3ca0467c50cb2c366bcb8463ee6e201b68  TerrainDev-Titulo-v28o-intro-original.w3x
e9a7f7a230ee9a9cb994f2597fb28b7e267aefadf60ac121c66f4d4bdad85e1a  TerrainDev-Titulo-v28o-prueba.w3x
784da5c1572bdd989691dfb0c846ec5907953c4de382e626b2f2fa90c9fc5418  TerrainDev-Titulo-v28o-lan.w3x
091d30e3e5abb54b6233875abf54cfbaa2f17e3ca0c594cb1ed4239b84ff64f0  TerrainDev-Titulo-v28o-jugadores.w3x
c960fc2f99255429d7f083b8979f446a237c52a60fe53dcef5036a1aad63e2c5  TerrainDev-Titulo-v28o-jugadores-registro.w3x
SUMS
(cd fuentes/v28p && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v28p distintas"; exit 1; }
# Objetos (w3b) e imp: iguales en las seis bases; se hacen una vez.
for f in war3map.w3b war3map.imp; do
  $W extract TerrainDev-Titulo-v28o.w3x "$f" -o $P/$f > /dev/null || exit 1
  for v in v28o-intro-original v28o-prueba v28o-lan v28o-jugadores v28o-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v28p.py $P/war3map.w3b $P/w3b || exit 1
python3 -I scripts/objetos_v28p.py $P/war3map.w3b $P/w3b2 > /dev/null && cmp -s $P/w3b $P/w3b2 || { echo "w3b distinto en dos pasadas"; exit 1; }
# Modelos de Raising Heart, dos veces e iguales.
for d in r1 r2; do
  node scripts/modelos_v28p.cjs fuentes/v28p $P/$d > $P/$d.log || exit 1
done
cat $P/r1.log
for f in RhRayo.mdx RhCirculo.mdx RhCirculoV.mdx; do cmp -s $P/r1/$f $P/r2/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
python3 -I - $P/war3map.imp $P/imp <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = ['war3mapImported\\' + f for f in ('RhRayo.mdx', 'RhCirculo.mdx', 'RhCirculoV.mdx', 'NanohaMidx.blp')]
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
PYEOF
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3b $P/w3b war3map.imp $P/imp >> $P/lista.tsv
for f in RhRayo.mdx RhCirculo.mdx RhCirculoV.mdx; do printf '%s\t%s\n' "war3mapImported\\$f" $P/r1/$f >> $P/lista.tsv; done
printf '%s\t%s\n' 'war3mapImported\NanohaMidx.blp' fuentes/v28p/NanohaMidx.blp >> $P/lista.tsv
for par in "v28o v28p" "v28o-intro-original v28p-intro-original" "v28o-prueba v28p-prueba" "v28o-lan v28p-lan" \
           "v28o-jugadores v28p-jugadores" "v28o-jugadores-registro v28p-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v28p.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v28p.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
nuevos={'war3mapImported\\\\'+f for f in ('RhRayo.mdx','RhCirculo.mdx','RhCirculoV.mdx','NanohaMidx.blp')}
assert dif=={'war3map.j','war3map.w3b','war3map.imp'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3b, imp; 4 nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v28p-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28p-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v28p-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v28p-lan/map.cfg
mkdir -p $P/jrx v28p-4j; $W mpq extract-all TerrainDev-Titulo-v28p-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v28p-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28p-4j/map.cfg
[ "$(diff $P/4j.cfg v28p-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v28p-4j/map.cfg
mkdir -p v28p-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28p-2j/map.cfg
[ "$(diff $P/4j.cfg v28p-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v28p-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v28p-4jb/map.cfg
[ "$(diff $P/4j.cfg v28p-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v28p v28p-intro-original v28p-prueba v28p-jugadores v28p-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
