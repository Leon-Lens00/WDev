#!/bin/bash
# v23k (24/11/2026): voces de los peruchos al matar unidades de oleada, sobre v23j. Audio: peruchos_v23k.py (fuentes/
# peruchos, copia de la carpeta de Leon); j: v23k.py; imp: las 45 voces en war3mapImported.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PY=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v23k-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
(cd fuentes/peruchos && sha256sum -c --quiet SHA256SUMS) || { echo "audios de los peruchos distintos"; exit 1; }
$W extract TerrainDev-Titulo-v23j.w3x war3map.imp -o $P/b0/war3map.imp > /dev/null || exit 1
$W extract TerrainDev-Titulo-v23j-prueba.w3x war3map.imp -o $P/b1/war3map.imp > /dev/null || exit 1
cmp -s $P/b0/war3map.imp $P/b1/war3map.imp || { echo "imp distinto entre bases"; exit 1; }
for d in a b; do
  $PY -I scripts/peruchos_v23k.py fuentes/peruchos $P/$d > $P/$d.log || exit 1
  (cd $P/$d && sha256sum *.mp3 peruchos.json) > $P/$d.sum
done
cmp -s $P/a.sum $P/b.sum || { echo "las voces no salen iguales dos veces"; exit 1; }
[ $(ls $P/a/*.mp3 | wc -l) = 45 ] || { echo "faltan voces"; exit 1; }
mkdir -p v23k; cp $P/a/peruchos.json v23k/peruchos-v23k.json
python3 -I - $P/b0/war3map.imp $P/war3map.imp <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read()
v, n = struct.unpack_from('<II', b, 0)
assert v == 1
nuevos = [f'war3mapImported\\PeruVoz{i:02d}.mp3' for i in range(1, 46)]
for p in nuevos:
    assert p.encode() not in b, p
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + 45) + b[8:] + b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos))
PYEOF
: > $P/lista.tsv
printf '%s\t%s\n' war3map.imp $P/war3map.imp >> $P/lista.tsv
for i in $(seq -w 1 45); do printf '%s\t%s\n' "war3mapImported\\PeruVoz$i.mp3" $P/a/PeruVoz$i.mp3 >> $P/lista.tsv; done
cut -f1 $P/lista.tsv | tail -n +2 > $P/nuevos-esperados.txt
for par in "v23j 3e27b92a2b7ad6931c8611ac27ceeb68d88a05829e291a06ed51498648d5fc01 v23k normal" \
           "v23j-prueba d20002dedf56cdcdf3e12935348124c5381372d0275ca74373dd0e85959302a0 v23k-prueba prueba"; do
  set -- $par; v=$1; H=$2; N=$3; m=$4
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v23k.py $v/war3map.j $N/war3map.j $P/a/peruchos.json $a || exit 1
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
assert set(difieren) <= {'(attributes)', '(listfile)', 'war3map.j', 'war3map.imp'}, difieren
assert sorted(d['OnlyInB']) == esperados, set(d['OnlyInB']) ^ set(esperados)
assert d['OnlyInA'] == [], d['OnlyInA']
print('difieren', len(difieren), *difieren, '; nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
tail -1 $P/a.log
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v23k v23k-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
