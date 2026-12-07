#!/bin/bash
# v33l-camara (07/12/2026): laboratorio de cámara tumbada sobre v33l-tienda (scripts/laboratorio_camara.py): placas de
# clic verticales y visibles a 4 alturas (modelos LabPlaca*.mdx generados de texturas-v19r/CuaHitTab.mdl).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33l-camara
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
B=TerrainDev-Titulo-v33l-tienda.w3x; O=TerrainDev-Titulo-v33l-camara.w3x; V=v33l-camara
echo "e0d5d4ce9cb4db2559461e467783d269468b135c8b2361d2b54b49790706f297  $B" | sha256sum -c --quiet || exit 1
$W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j v33l-tienda/war3map.j || { echo "j distinto"; exit 1; }
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/laboratorio_camara.py $P/in.j $P/$d/war3map.j > /dev/null || exit 1
  python3 -I scripts/laboratorio_camara.py --modelos texturas-v19r/CuaHitTab.mdl $P/$d/m > /dev/null || exit 1
done
diff -r $P/a $P/b > /dev/null || { echo "dos pasadas distintas"; exit 1; }
mkdir -p $V; cp $P/a/war3map.j $V/
$PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
$W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
python3 -I scripts/nombre_version.py $P/in.wts $P/out.wts $V || exit 1
$W mpq extract-all $B -o $P/xb > /dev/null || exit 1
python3 -I - $P/xb "$PWD/$V/war3map.j" $P/out.wts $P <<'PY' || exit 1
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
filas += [('war3mapImported\\' + f.name, str(f)) for f in sorted((P / 'a' / 'm').iterdir())]
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
PY
python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
$W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
{ head -c 512 $B; cat $P/c1.mpq; } > $O
$W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "reextracción del j distinta"; exit 1; }
$W extract $O 'war3mapImported\LabPlacaR3.mdx' -o $P/re2 > /dev/null && cmp -s $P/re2 $P/a/m/LabPlacaR3.mdx || { echo "modelo distinto"; exit 1; }
$W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
sha256sum $O
rm -rf -- $P
