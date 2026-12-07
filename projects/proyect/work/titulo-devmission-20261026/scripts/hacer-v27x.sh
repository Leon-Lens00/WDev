#!/bin/bash
# v27x (30/11/2026), sobre v27w: Fénix elegible en la celda 3 (v27x.py, objetos_v27x.py; técnicas 89-92), con retrato
# (retrato_fenix_v27x.cjs), frente del MVP (mvp_frente.cjs + mvp_limpio.cjs) e icono de barra (HealthIconTauren con
# BTNMarkOfFire). Seis variantes; LAN, 4j, 2j y 4jb rehacen map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v27x-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/r1 $P/r2
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
e628e6de250efbde9473fb6ccf19c0a2d9515152d764ff80b8c467f4d03637ab  TerrainDev-Titulo-v27w.w3x
71a2d15b56ab435efbcb8b223b1cc60f496db5f1595c1b1b6252a241e1d006b1  TerrainDev-Titulo-v27w-intro-original.w3x
36c5d4a1f6fbac7147dce6c2678e5dd3e26bc07a90112fd57837a0dff983a39b  TerrainDev-Titulo-v27w-prueba.w3x
7bc1f6ed394d0f40dbb2364f53572442e2afe3aacd4b14f832c513eeb452fc22  TerrainDev-Titulo-v27w-lan.w3x
fa14808ce83399b1ea417562b4cad360e1252911e7cc16b9bb1db97dd72f33a7  TerrainDev-Titulo-v27w-jugadores.w3x
eda85a049182cc228f204c1cc12e55557e7e378e3e1de6c7da575d24daa942cf  TerrainDev-Titulo-v27w-jugadores-registro.w3x
SUMS
(cd fuentes/v27x && sha256sum -c --quiet SHA256SUMS) || { echo "fuentes de v27x distintas"; exit 1; }
# Objetos e imports: iguales en las seis bases; se hacen una vez.
for f in war3map.w3u war3map.w3a war3map.w3b war3map.imp 'UI\HealthBarsHorizontal\HealthIconTauren.mdx'; do
  n=$(echo "$f" | tr '\\' '_')
  $W extract TerrainDev-Titulo-v27w.w3x "$f" -o $P/$n > /dev/null || exit 1
  for v in v27w-intro-original v27w-prueba v27w-lan v27w-jugadores v27w-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$n || { echo "$v: $f distinto"; exit 1; }
  done
done
# Modelos dos veces: tienen que salir iguales.
for d in r1 r2; do
  node scripts/retrato_fenix_v27x.cjs fuentes/v27x $P/$d > $P/$d.log || exit 1
  node scripts/mvp_frente.cjs fuentes/v27x/phoenix.mdx $P/$d/mvp1.mdx >> $P/$d.log || exit 1
  node scripts/mvp_limpio.cjs $P/$d/mvp1.mdx $P/$d/MvpFrenteFenix.mdx >> $P/$d.log || exit 1
  rm -f -- $P/$d/mvp1.mdx
  (cd $P/$d && sha256sum RetratoFenix.mdx MvpFrenteFenix.mdx) > $P/$d.sum
done
cmp -s $P/r1.sum $P/r2.sum || { echo "los modelos no salen iguales dos veces"; exit 1; }
python3 -I - $P/UI_HealthBarsHorizontal_HealthIconTauren.mdx $P/r1/HealthIconFenix.mdx <<'PYEOF' || exit 1
import sys
b = open(sys.argv[1], 'rb').read()
viejo = b'ReplaceableTextures\\CommandButtons\\BTNTauren.blp'
assert b.count(viejo) == 1
i = b.index(viejo)
nuevo = b[:i] + b'ReplaceableTextures\\CommandButtons\\BTNMarkOfFire.blp'.ljust(260, b'\0') + b[i + 260:]
assert len(nuevo) == len(b)
open(sys.argv[2], 'wb').write(nuevo)
PYEOF
python3 -I scripts/objetos_v27x.py $P/war3map.w3u $P/war3map.w3a $P/war3map.w3b $P/w3u $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v27x.py $P/war3map.w3u $P/war3map.w3a $P/war3map.w3b $P/w3u2 $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3u w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
python3 -I - $P/war3map.imp $P/imp <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = ['war3mapImported\\RetratoFenix.mdx', 'war3mapImported\\MvpFrenteFenix.mdx',
          'UI\\HealthBarsHorizontal\\HealthIconFenix.mdx']
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
PYEOF
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a war3map.w3b $P/w3b war3map.imp $P/imp >> $P/lista.tsv
printf '%s\t%s\n' 'war3mapImported\RetratoFenix.mdx' $P/r1/RetratoFenix.mdx 'war3mapImported\MvpFrenteFenix.mdx' $P/r1/MvpFrenteFenix.mdx >> $P/lista.tsv
printf '%s\t%s\n' 'UI\HealthBarsHorizontal\HealthIconFenix.mdx' $P/r1/HealthIconFenix.mdx >> $P/lista.tsv
for par in "v27w v27x" "v27w-intro-original v27x-intro-original" "v27w-prueba v27x-prueba" "v27w-lan v27x-lan" \
           "v27w-jugadores v27x-jugadores" "v27w-jugadores-registro v27x-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27x.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27x.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
nuevos={'war3mapImported\\\\RetratoFenix.mdx','war3mapImported\\\\MvpFrenteFenix.mdx','UI\\\\HealthBarsHorizontal\\\\HealthIconFenix.mdx'}
assert dif=={'war3map.j','war3map.w3u','war3map.w3a','war3map.w3b','war3map.imp'} and d['OnlyInA']==[] and set(d['OnlyInB'])==nuevos,(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a, w3b, imp; 3 nuevos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27x-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27x-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27x-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27x-lan/map.cfg
mkdir -p $P/jrx v27x-4j; $W mpq extract-all TerrainDev-Titulo-v27x-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27x-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27x-4j/map.cfg
[ "$(diff $P/4j.cfg v27x-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27x-4j/map.cfg
mkdir -p v27x-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27x-2j/map.cfg
[ "$(diff $P/4j.cfg v27x-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v27x-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27x-4jb/map.cfg
[ "$(diff $P/4j.cfg v27x-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27x v27x-intro-original v27x-prueba v27x-jugadores v27x-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
