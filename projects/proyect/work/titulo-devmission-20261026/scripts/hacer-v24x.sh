#!/bin/bash
# v24x (26/11/2026), sobre v24w: noche más oscura (meseta a las 23 h en el modelo de día y noche).
# j: v24x.py (+ prueba_v24x.py en la -prueba); modelos de día y noche de noche_v24x.cjs.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v24x-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
01cabf603d35a46e70c78229a9160d04ed0ba084b3bab1b9988ebe9200187ed9  TerrainDev-Titulo-v24w.w3x
ebe4c4aded000220d8c9259a5c95ce24a16ae4c586ba0b6cd94451173d28daf1  TerrainDev-Titulo-v24w-intro-original.w3x
4e144e56dc60b8d14cb132da33677c716f3dfbd0b1946edc6a5b21461dc3daf4  TerrainDev-Titulo-v24w-prueba.w3x
SUMS
mkdir -p noche-v24x && node scripts/noche_v24x.cjs dia-v14zi noche-v24x > /dev/null || exit 1
: > $P/lista.tsv
for t in Terrain Unit; do printf 'war3mapImported\\DNCDarkNightsLordaeron%s.mdx\tnoche-v24x/DNCDarkNightsLordaeron%s.mdx\n' $t $t >> $P/lista.tsv; done
hacer_j() { python3 -I scripts/v24x.py $1 $P/s.j > /dev/null || return 1
  case $3 in *-prueba) python3 -I scripts/prueba_v24x.py $P/s.j $2 ;; *) cp $P/s.j $2 ;; esac; }
for par in "v24w v24x" "v24w-intro-original v24x-intro-original" "v24w-prueba v24x-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  E=$Bv/war3map.j
  hacer_j $E $N/war3map.j $N || exit 1
  hacer_j $E $P/dos.j $N > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
  python3 -I - $P/$N-diff.json <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3mapImported\\DNCDarkNightsLordaeronTerrain.mdx', 'war3mapImported\\DNCDarkNightsLordaeronUnit.mdx'}, difieren
assert d['OnlyInB'] == [] and d['OnlyInA'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), *difieren)
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v24x v24x-intro-original v24x-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
