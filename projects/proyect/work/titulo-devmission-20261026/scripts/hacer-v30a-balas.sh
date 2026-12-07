#!/bin/bash
# v30a-balas (02/12/2026): dos pruebas sobre v30a-prueba, tabla de choques de las balas encendida (tabla) y apagada Con argumentos, sólo esos modos (motor: SetUnitPosition, 03/12).
# (sin), con 4 y luego 8 tiradores simulados disparando al azar (balas_v30a.py). Cambian j y wts.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v30a-balas-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30a-prueba.w3x
echo "7ccc8653650804ae6a5eb220bc50d46d81dc7c3de1c6154e1c4bf323da07590b  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j v30a-prueba/war3map.j || { echo "la base no coincide con v30a-prueba/war3map.j"; exit 1; }
$W extract $B war3map.wts -o $P/base.wts > /dev/null || exit 1
for modo in ${@:-tabla sin}; do
  N=v30a-balas-$modo; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  if [ $modo = comparar ] || [ $modo = sinpathing ]; then   # motor + lo que habría hecho la tabla (comparar_v30a.py)
    X=; [ $modo = sinpathing ] && X=sinpathing
    python3 -I scripts/balas_v30a.py motor v30a-prueba/war3map.j $P/motor.j > /dev/null || exit 1
    python3 -I scripts/comparar_v30a.py $P/motor.j $N/war3map.j $X || exit 1
    python3 -I scripts/comparar_v30a.py $P/motor.j $P/dos.j $X > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  else
  python3 -I scripts/balas_v30a.py $modo v30a-prueba/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/balas_v30a.py $modo v30a-prueba/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  fi
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  python3 -I scripts/nombre_version.py $P/base.wts $P/$N.wts $N || exit 1
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  $W mpq add $P/c0.w3x war3map.wts --file $P/$N.wts -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W extract $O war3map.wts -o $P/re > /dev/null && cmp -s $P/re $P/$N.wts || { echo "$N: reextracción del wts distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j y wts')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
