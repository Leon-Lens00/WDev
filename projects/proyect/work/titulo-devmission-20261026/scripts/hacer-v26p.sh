#!/bin/bash
# v26p (27/11/2026), sobre v26o: borde este de la selva abierto (selva_borde_v26p.py, war3map.wpm), modo de juego en la
# selección, cuadros fuera antes del fundido, músicas de los 9 mapas (temas 11-17) y Heat Capacity en el diálogo
# (musica_v26p.py, guardadas en musica-v26p/nivelada), "Tus mejoras" sin las que están al máximo (v26p.py).
# Mapas: v26p, v26p-intro-original, v26p-prueba (selva directa, registros), v26p-lan (la -prueba con un registro por
# jugador, map.cfg para ydhost) y v26p-jugadores (completo, sin registros, 35 vidas).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26p-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
d1e6c568187c2c169b7c77325ca7577cb274fea52ba0be022e15aace99537272  TerrainDev-Titulo-v26o.w3x
035c5e7ed06428f46423f5356e15ac3b3892f6bafc5bf9647c88c1a6f1677209  TerrainDev-Titulo-v26o-intro-original.w3x
4c8d0079ae3fd85072bf265393f64280fe82a252e402033b4a69a3ea0e1dc282  TerrainDev-Titulo-v26o-prueba.w3x
SUMS
(cd musica-v26p/origen && sha256sum -c --quiet SHA256SUMS) || { echo "canciones de origen cambiadas"; exit 1; }
(cd musica-v26p/nivelada && sha256sum -c --quiet SHA256SUMS) || { echo "canciones niveladas cambiadas"; exit 1; }
# --- paso de la selva: el mismo wpm en las tres bases, borde abierto en dos pasadas iguales ---
for Bv in v26o v26o-intro-original v26o-prueba; do
  $W extract TerrainDev-Titulo-$Bv.w3x war3map.wpm -o $P/$Bv.wpm > /dev/null && cmp -s $P/$Bv.wpm v26m/war3map.wpm || { echo "wpm de $Bv distinto"; exit 1; }
done
python3 -I scripts/selva_borde_v26p.py $P/v26o.wpm puntos/zandalari-terreno/war3map.wpm v26m/zandalari.json $P/a.wpm || exit 1
python3 -I scripts/selva_borde_v26p.py $P/v26o.wpm puntos/zandalari-terreno/war3map.wpm v26m/zandalari.json $P/b.wpm > /dev/null || exit 1
cmp -s $P/a.wpm $P/b.wpm || { echo "wpm distinto en dos pasadas"; exit 1; }
mkdir -p v26p; cp $P/a.wpm v26p/war3map.wpm
: > $P/lista.tsv
printf '%s\t%s\n' war3map.wpm v26p/war3map.wpm >> $P/lista.tsv
for f in $(seq -f 'OleadaTema%g.mp3' 11 17) DialogoTema.mp3; do printf '%s\t%s\n' "war3mapImported\\$f" musica-v26p/nivelada/$f >> $P/lista.tsv; done
[ $(wc -l < $P/lista.tsv) = 9 ] || { echo "lista incompleta"; exit 1; }
for par in "v26o v26p -" "v26o-intro-original v26p-intro-original -" "v26o-prueba v26p-prueba -" \
           "v26o-prueba v26p-lan --lan" "v26o v26p-jugadores --jugadores"; do
  set -- $par; Bv=$1; N=$2; OP=$3; [ "$OP" = - ] && OP=
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v26p.py $Bv/war3map.j $N/war3map.j $OP > /dev/null || exit 1
  python3 -I scripts/v26p.py $Bv/war3map.j $P/dos.j $OP > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción de $n distinta"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
nuevos={x if isinstance(x,str) else x.get('Name') for x in d['OnlyInB']}
esp={'war3mapImported\\\\OleadaTema%d.mp3'%i for i in range(11,18)}|{'war3mapImported\\\\DialogoTema.mp3'}
assert dif=={'war3map.j','war3map.wpm'} and d['OnlyInA']==[] and nuevos==esp,(dif,d['OnlyInA'],nuevos)
print('difieren j y wpm; nuevos', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
# --- map.cfg de ydhost para la LAN ---
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v26p-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v26p-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v26p-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v26p-lan/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26p v26p-intro-original v26p-prueba v26p-jugadores; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
