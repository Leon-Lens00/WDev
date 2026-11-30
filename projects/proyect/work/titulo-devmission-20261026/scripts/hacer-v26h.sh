#!/bin/bash
# v26h (27/11/2026), sobre v26g: doodads de la Costa del Caribe sin luz (doodads_v26h.cjs, método de v25z).
# Cambian los 15 modelos importados con luz (mismo nombre en el MPQ); el j sólo en la -prueba (registro v26h-1.txt).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26h-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
0a6b08629b60002d4709d4ddb83257bab3597568ebadb4c848f69d0650ef5057  TerrainDev-Titulo-v26g.w3x
e623e58cb2f57dd2068e53e185d253e81e3a12b13766d0f396e3d30abd40a87f  TerrainDev-Titulo-v26g-intro-original.w3x
77c726ef88accdc825d3928299a96514378744a6f70d7e7fdec488a15e75f764  TerrainDev-Titulo-v26g-prueba.w3x
SUMS
# --- modelos: dos pasadas iguales, sin luz ---
I=puntos/caribe-terreno/imports; D=doodads-v26h
node scripts/doodads_v26h.cjs $I $P/dos > /dev/null || exit 1
node scripts/doodads_v26h.cjs $I $D > /dev/null || exit 1
LISTA=$P/lista.tsv
grep -iE 'lantern|\\Lt[A-Za-z]*light\.|HFMWindow.*IR\.|LightHouse1-1\.' $I/../imports.tsv > $LISTA
[ $(wc -l < $LISTA) = 15 ] || { echo "lista: $(wc -l < $LISTA) modelos"; exit 1; }
while IFS=$'\t' read -r nombre rel; do
  cmp -s "$P/dos/$rel" "$D/$rel" || { echo "$rel distinto en dos pasadas"; exit 1; }
  python3 -I -c "import sys;b=open(sys.argv[1],'rb').read();assert b[:4]==b'MDLX' and b'LITE' not in b" "$D/$rel" || { echo "$rel con luz"; exit 1; }
done < $LISTA
for par in "v26g v26h" "v26g-intro-original v26h-intro-original" "v26g-prueba v26h-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  while IFS=$'\t' read -r nombre rel; do
    $W extract $B "$nombre" -o $P/m > /dev/null && cmp -s $P/m "$I/$rel" || { echo "$N: $nombre de la base distinto"; exit 1; }
  done < $LISTA
  cp $B $P/c0.w3x; CAMBIA=""
  case $N in *-prueba)
    python3 -I scripts/prueba_v26h.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
    bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
    $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
    CAMBIA=war3map.j ;;
  *) cp $Bv/war3map.j $N/war3map.j ;;
  esac
  while IFS=$'\t' read -r nombre rel; do
    $W mpq add $P/c0.w3x "$nombre" --file "$D/$rel" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  done < $LISTA
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r nombre rel; do
    $W extract $O "$nombre" -o $P/re > /dev/null && cmp -s $P/re "$D/$rel" || { echo "$N: reextracción de $nombre distinta"; exit 1; }
  done < $LISTA
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json $LISTA $CAMBIA <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
esperado = {l.split('\t')[0].casefold() for l in open(sys.argv[2], encoding='utf-8') if l.strip()} | {x.casefold() for x in sys.argv[3:]}
difieren = {x['Name'].casefold() for x in d['Differences']} - {'(attributes)', '(listfile)'}
assert difieren == esperado, sorted(difieren ^ esperado)
assert d['OnlyInB'] == [] and d['OnlyInA'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren))
PYEOF
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26h v26h-intro-original v26h-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
