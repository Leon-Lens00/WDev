#!/bin/bash
# LabCamara-vacio2 (07/12/2026): variante 2 del laboratorio vacío: cámara horizontal y cuadrícula proporcionada.
# copia de CalibracionYDWE.w3x; placas LabPlaca*.mdx de laboratorio_camara.py --modelos.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/lab-vacio2
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
B=/home/snz/Documentos/ChatGPT/FrozenThone/maps/pruebas-ydwe/CalibracionYDWE.w3x; O=LabCamara-vacio2.w3x; V=lab-vacio2
cp $B $P/base.w3x
$W mpq extract-all $P/base.w3x -o $P/xb > /dev/null || exit 1
for d in a b; do
  python3 -I scripts/laboratorio_vacio.py $P/xb $P/$d 2 > /dev/null || exit 1
  python3 -I scripts/laboratorio_camara.py --modelos texturas-v19r/CuaHitTab.mdl $P/$d/m > /dev/null || exit 1
done
diff -r $P/a $P/b > /dev/null || { echo "dos pasadas distintas"; exit 1; }
mkdir -p $V; cp $P/a/war3map.j $V/
$PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
python3 -I - $P/xb $P/a $P <<'PY' || exit 1
import sys
from pathlib import Path
x, A, P = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
nuevos = {n: str(A / n) for n in ('war3map.j', 'war3map.w3e', 'war3map.doo', 'war3map.shd')}
filas = []
for p in sorted(x.rglob('*')):
    if p.is_file():
        n = str(p.relative_to(x)).replace('/', '\\')
        if n in ('(attributes)', '(listfile)', '(signature)'):
            continue
        filas.append((n, nuevos.get(n.lower(), str(p))))
filas += [('war3mapImported\\' + f.name, str(f)) for f in sorted((A / 'm').iterdir())]
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
PY
python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
$W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
{ head -c 512 $P/base.w3x; cat $P/c1.mpq; } > $O
for n in war3map.j war3map.w3e war3map.doo; do
  $W extract $O $n -o $P/re > /dev/null && cmp -s $P/re $P/a/$n || { echo "reextracción de $n distinta"; exit 1; }
done
$W extract $O 'war3mapImported\LabPlacaR3.mdx' -o $P/re2 > /dev/null && cmp -s $P/re2 $P/a/m/LabPlacaR3.mdx || { echo "modelo distinto"; exit 1; }
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
