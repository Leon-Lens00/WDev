#!/bin/bash
# v27u-sindecorado (30/11/2026): v27u-jugadores-registro sin doodads ni destructibles colocados, para medir memoria.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
P=/tmp/claude-1000/v27u-sindecorado
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v27u-jugadores-registro.w3x; O=TerrainDev-Titulo-v27u-sindecorado.w3x
echo "15f0f667d1bd33ad86be8c01157c7e02e031d412b4b27844877705822d20bc7e  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.doo -o $P/viejo.doo > /dev/null || exit 1
python3 -I scripts/sindecorado_v27u.py $P/viejo.doo $P/nuevo.doo || exit 1
$W mpq add $B war3map.doo --file $P/nuevo.doo -o $P/c.w3x > /dev/null || exit 1
{ head -c 512 $B; tail -c +513 $P/c.w3x; } > $O
$W extract $O war3map.doo -o $P/re > /dev/null && cmp -s $P/re $P/nuevo.doo || { echo "reextracción distinta"; exit 1; }
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.doo'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difiere sólo war3map.doo')" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
ls -l $B $O | awk '{print $5, $9}'; sha256sum $O
rm -rf -- $P
