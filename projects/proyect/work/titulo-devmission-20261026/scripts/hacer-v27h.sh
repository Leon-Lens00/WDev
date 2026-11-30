#!/bin/bash
# v27h (29/11/2026), sobre v27g: rayos de Ivan que se borran y R con carga de una copia (v27h.py), copia hCpI y texto
# de AIq4 (objetos_v27h.py). Cambian j, w3u y w3a. Seis variantes; LAN y 4 rehacen map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27h-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
882388a1c38ddb0a352bf88e362b7ade04b27fb35a0a11365ab20b27407e5b7f  TerrainDev-Titulo-v27g.w3x
c6eceb67d5d96b38ca2f330e9bf5a0593144dc5b1488a04822a3a7e647b28872  TerrainDev-Titulo-v27g-intro-original.w3x
0848b7d2e84254b1dfd927fcbe4e533a73edc0b01481e277be76b57fd53e885d  TerrainDev-Titulo-v27g-prueba.w3x
e92d4d98616c2da3e87a5f2223fd7cc927d965d278061c4a22b79a1dd17a6fd2  TerrainDev-Titulo-v27g-lan.w3x
c15976449ddd7502eb6ef7d31bd1966d92a55d264e2c9b3ba543f0c36b83fe39  TerrainDev-Titulo-v27g-jugadores.w3x
74c36ef6a7bbd9632fa23ef175c65e2dcd9cdbf52d9a2db0b22d4ca98f161137  TerrainDev-Titulo-v27g-jugadores-registro.w3x
SUMS
# Objetos: iguales en las seis bases; se hacen una vez.
for f in war3map.w3u war3map.w3a; do
  $W extract TerrainDev-Titulo-v27g.w3x "$f" -o $P/$f > /dev/null || exit 1
  for v in v27g-intro-original v27g-prueba v27g-lan v27g-jugadores v27g-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v27h.py $P/war3map.w3u $P/war3map.w3a $P/w3u $P/w3a || exit 1
python3 -I scripts/objetos_v27h.py $P/war3map.w3u $P/war3map.w3a $P/w3u2 $P/w3a2 > /dev/null || exit 1
for f in w3u w3a; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a >> $P/lista.tsv
for par in "v27g v27h" "v27g-intro-original v27h-intro-original" "v27g-prueba v27h-prueba" "v27g-lan v27h-lan" \
           "v27g-jugadores v27h-jugadores" "v27g-jugadores-registro v27h-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27h.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27h.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j','war3map.w3u','war3map.w3a'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27h-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27h-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27h-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27h-lan/map.cfg
mkdir -p $P/jrx v27h-4j; $W mpq extract-all TerrainDev-Titulo-v27h-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27h-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27h-4j/map.cfg
[ "$(diff $P/4j.cfg v27h-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27h-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27h v27h-intro-original v27h-prueba v27h-jugadores v27h-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
