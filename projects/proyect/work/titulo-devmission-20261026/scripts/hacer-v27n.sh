#!/bin/bash
# v27n (29/11/2026), sobre v27m: música +35 % (temas a volumen 113, v27n.py) y OleadaTema15-17, IntroCancion y PresTema
# igualados por energía media (musica_v27n.py). Cambian j y cinco mp3. Seis variantes; LAN y 4 rehacen map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27n-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
ee821bc5712a86cf6e21963da874ca7fc947cec646e97b76144a4f65825616de  TerrainDev-Titulo-v27m-intro-original.w3x
69ebf372b564b0d489623445c45b12448ee8f42dd7e0399faed626df90ea8d3d  TerrainDev-Titulo-v27m-jugadores-registro.w3x
73595b238d4549dd2103bb67816bee9d995764f3012e28aef6849845c4c4a53f  TerrainDev-Titulo-v27m-jugadores.w3x
11568a268371d174b660db4a6898cea7b0c74149877e8d3ced0a5e2862238c1c  TerrainDev-Titulo-v27m-lan.w3x
c46764d08dc59e4f100b1fd04565edb3a7e4191488793e661379e55460f628c9  TerrainDev-Titulo-v27m-prueba.w3x
8243313c0184f60f429e25ab992d67c95c0f2296f7ab92b0bd22ee137c8bbd4e  TerrainDev-Titulo-v27m.w3x
SUMS
# Músicas: iguales en las seis bases; se hacen una vez.
(cd musica-v26p/origen && sha256sum -c --quiet SHA256SUMS) || { echo "canciones de origen cambiadas"; exit 1; }
mkdir -p $P/mus
for f in IntroCancion.mp3 PresTema.mp3; do
  $W extract TerrainDev-Titulo-v27m.w3x "war3mapImported\\$f" -o $P/mus/$f > /dev/null || exit 1
  for v in v27m-intro-original v27m-prueba v27m-lan v27m-jugadores v27m-jugadores-registro; do
    $W extract TerrainDev-Titulo-$v.w3x "war3mapImported\\$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/mus/$f || { echo "$v: $f distinto"; exit 1; }
  done
done
python3 -I scripts/musica_v27n.py musica-v26p/origen $P/mus $P/niv || exit 1
python3 -I scripts/musica_v27n.py musica-v26p/origen $P/mus $P/niv2 > /dev/null || exit 1
for f in OleadaTema15.mp3 OleadaTema16.mp3 OleadaTema17.mp3 IntroCancion.mp3 PresTema.mp3; do
  cmp -s $P/niv/$f $P/niv2/$f || { echo "$f distinto en dos pasadas"; exit 1; }
done
: > $P/lista.tsv
for f in OleadaTema15.mp3 OleadaTema16.mp3 OleadaTema17.mp3 IntroCancion.mp3 PresTema.mp3; do
  printf '%s\t%s\n' "war3mapImported\\$f" $P/niv/$f >> $P/lista.tsv
done
for par in "v27m v27n" "v27m-intro-original v27n-intro-original" "v27m-prueba v27n-prueba" "v27m-lan v27n-lan" \
           "v27m-jugadores v27n-jugadores" "v27m-jugadores-registro v27n-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27n.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27n.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert dif=={'war3map.j'}|{'war3mapImported\\\\'+f for f in ('OleadaTema15.mp3','OleadaTema16.mp3','OleadaTema17.mp3','IntroCancion.mp3','PresTema.mp3')} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j y 5 mp3')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27n-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27n-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27n-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27n-lan/map.cfg
mkdir -p $P/jrx v27n-4j; $W mpq extract-all TerrainDev-Titulo-v27n-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27n-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27n-4j/map.cfg
[ "$(diff $P/4j.cfg v27n-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27n-4j/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27n v27n-intro-original v27n-prueba v27n-jugadores v27n-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
