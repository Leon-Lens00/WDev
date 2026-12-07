#!/bin/bash
# v32x-diag (06/12/2026): v32x con registro de cada paso de la carga (scripts/diag_v32x.py) para hallar el cierre.
# Sólo cambia el war3map.j. Registro en CustomMapData/lat/v32x-diag.txt.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32x-diag-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
echo "6e8031180d6170364528f7c555783b57d7d77e3f0b10796cac94bacab060fb7a  TerrainDev-Titulo-v32x.w3x" | sha256sum -c --quiet || exit 1
B=TerrainDev-Titulo-v32x.w3x; N=v32x-diag; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
$W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j v32x/war3map.j || { echo "j de v32x distinto"; exit 1; }
python3 -I scripts/diag_v32x.py v32x/war3map.j $P/a.j || exit 1
python3 -I scripts/diag_v32x.py v32x/war3map.j $P/b.j > /dev/null || exit 1
cmp -s $P/a.j $P/b.j || { echo "dos pasadas distintas"; exit 1; }
cp $P/a.j $N/war3map.j
$PJ $N/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$N: pJASS correcto" || { echo "$N: pJASS falla"; exit 1; }
$W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
python3 -I scripts/nombre_version.py $P/in.wts $P/out.wts $N || exit 1
$W mpq extract-all $B -o $P/xb > /dev/null || exit 1
python3 -I - $P/xb "$PWD/$N/war3map.j" $P/out.wts $P <<'PY' || exit 1
import sys
from pathlib import Path
x, J, WTS, P = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
filas = []
for p in sorted(x.rglob('*')):
    if p.is_file():
        n = str(p.relative_to(x)).replace('/', '\\')
        if n in ('(attributes)', '(listfile)'):
            continue
        filas.append((n, {'war3map.j': J, 'war3map.wts': WTS}.get(n.lower(), str(p))))
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
print('miembros', len(filas) - 1)
PY
python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
$W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
{ head -c 512 $B; cat $P/c1.mpq; } > $O
$W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "reextracción del j distinta"; exit 1; }
$W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'},dif
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if n.lower()!='(attributes)']
print('frente a v32x: sólo cambian j y wts')" || exit 1
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
