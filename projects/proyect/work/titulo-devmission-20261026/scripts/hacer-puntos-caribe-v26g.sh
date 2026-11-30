#!/bin/bash
# v26g (27/11/2026): puntos/Caribe-Puntos.w3x, mapa para que Leon mueva y añada puntos del Caribe en el editor.
# Base: su guardado de VP (guardado-vp-1747/VP-Puntos.w3x, misma malla 352 × 448, sin imports). Se cambian terreno y
# doodads por los de v26f (w3e, wpm, shd, doo, w3d, w3b), las unidades por puntos_caribe_v26g.py y se añaden los 189
# imports del Caribe (modelos y texturas de sus doodads) con su war3map.imp. w3i, w3u, j y demás, los de su guardado.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/puntos-caribe
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=puntos/guardado-vp-1747/VP-Puntos.w3x; O=puntos/Caribe-Puntos.w3x
(cd puntos/guardado-vp-1747 && sha256sum -c --quiet SHA256SUMS) || exit 1
$W extract $B war3mapUnits.doo -o $P/u > /dev/null && cmp -s $P/u puntos/guardado-vp-1747/war3mapUnits.doo || { echo "unidades del guardado distintas"; exit 1; }
python3 -I scripts/puntos_caribe_v26g.py crear puntos/guardado-vp-1747/war3mapUnits.doo puntos-v26f.json $P/war3mapUnits.doo || exit 1
python3 -I - $P/war3map.imp puntos/caribe-terreno/imports.tsv <<'PYEOF' || exit 1
import struct, sys
filas = [l.split('\t')[0] for l in open(sys.argv[2], encoding='utf-8').read().splitlines() if l]
open(sys.argv[1], 'wb').write(struct.pack('<II', 1, len(filas)) + b''.join(b'\r' + f.encode('utf-8') + b'\0' for f in filas))
PYEOF
declare -A F=([war3map.w3e]=v26f/war3map.w3e [war3map.wpm]=v26f/war3map.wpm [war3map.shd]=v26f/war3map.shd
  [war3map.doo]=v26f/war3map.doo [war3map.w3d]=v26f/war3map.w3d [war3map.w3b]=v26f/war3map.w3b
  [war3map.imp]=$P/war3map.imp [war3mapUnits.doo]=$P/war3mapUnits.doo)
cp $B $P/c0.w3x
for m in "${!F[@]}"; do
  $W mpq add $P/c0.w3x $m --file ${F[$m]} -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
done
while IFS=$'\t' read -r nombre rel; do
  $W mpq add $P/c0.w3x "$nombre" --file "puntos/caribe-terreno/imports/$rel" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
done < puntos/caribe-terreno/imports.tsv
{ head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
[ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "cabecera"; exit 1; }
for m in "${!F[@]}"; do
  $W extract $O $m -o $P/re > /dev/null && cmp -s $P/re ${F[$m]} || { echo "reextracción de $m distinta"; exit 1; }
done
while IFS=$'\t' read -r nombre rel; do
  $W extract $O "$nombre" -o $P/re > /dev/null && cmp -s $P/re "puntos/caribe-terreno/imports/$rel" || { echo "import $nombre"; exit 1; }
done < puntos/caribe-terreno/imports.tsv
$W mpq bytes-diff $B $O --json > $P/diff.json || exit 1
python3 -I - $P/diff.json puntos/caribe-terreno/imports.tsv "${!F[@]}" <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
imports = {l.split('\t')[0].casefold() for l in open(sys.argv[2], encoding='utf-8') if l.strip()}
dif = {x['Name'].casefold() for x in d['Differences']} - {'(attributes)', '(listfile)'}
nuevos = {n.casefold() for n in d['OnlyInB']} - {'(attributes)', '(listfile)'}
assert d['OnlyInA'] == [] and dif | nuevos == set(m.casefold() for m in sys.argv[3:]) | imports, (sorted(dif), len(nuevos))
print('cambiados', len(dif), 'nuevos', len(nuevos))
PYEOF
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
