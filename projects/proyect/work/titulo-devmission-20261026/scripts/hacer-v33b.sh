#!/bin/bash
# v33b (06/12/2026), sobre v33a (scripts/v33b.py, objetos_v33b.py): la presentación usa el id y el modelo del jefe
# ('zj') como efecto; fuera las 140 unidades 'yp'. Cambian war3map.j, wts y w3u.
# Variantes: v33b y v33b-lan.
# Informe: Proyect/informes/errores/2026-12-06-212000-devmission-v32w-cierre-al-cargar.md.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33b-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
2316971f23c0dcda6fc504a299f6db2b5a5fd262013920291b601f24e87e0af4  TerrainDev-Titulo-v33a.w3x
75f2e5b0da1b34044e7301664d6f279cdf8acd8abb2e9e5397b122a509f90b0b  TerrainDev-Titulo-v33a-lan.w3x
SUMS
$W extract TerrainDev-Titulo-v33a.w3x war3map.w3u -o $P/w3u > /dev/null || exit 1
for V in v33a v33a-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/v33b.py v33a/war3map.j $P/$d/v33b.j > $P/$d.txt || exit 1
  python3 -I scripts/v33b.py v33a-lan/war3map.j $P/$d/v33b-lan.j >> $P/$d.txt || exit 1
  python3 -I scripts/objetos_v33b.py $P/w3u $P/$d/w3u >> $P/$d.txt || exit 1
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in v33b v33b-lan; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j
  $PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

for V in v33b v33b-lan; do
  case $V in v33b-lan) B=TerrainDev-Titulo-v33a-lan.w3x;; *) B=TerrainDev-Titulo-v33a.w3x;; esac
  O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/out.wts $V || exit 1
  rm -rf -- $P/xb; $W mpq extract-all $B -o $P/xb > /dev/null || exit 1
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
        filas.append((n, {'war3map.j': J, 'war3map.wts': WTS, 'war3map.w3u': str(P / 'a' / 'w3u')}.get(n.lower(), str(p))))
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
print('miembros', len(filas) - 1)
PY
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "$V: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3map.w3u'},dif
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if n.lower()!='(attributes)']
print('$V frente a v33a: sólo cambian j, wts y w3u')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33b-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33b-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33b-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
