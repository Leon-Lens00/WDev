#!/bin/bash
# v32y (06/12/2026), sobre v32x. Arreglo del cierre al cargar (desde v32n): UserInterface_ApplySkin no pone pieles
# cuya textura importada falta en el mapa (scripts/v32y.py). Sólo cambian war3map.j y wts.
# Variantes: v32y, v32y-lan y v32y-diag (registro de la carga y de la entrada a la partida, scripts/diag_v32y.py, lat/v32y-diag.txt).
# Informe: Proyect/informes/errores/2026-12-06-212000-devmission-v32w-cierre-al-cargar.md.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32y-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
6e8031180d6170364528f7c555783b57d7d77e3f0b10796cac94bacab060fb7a  TerrainDev-Titulo-v32x.w3x
08a611c68dcac645c45c03228f413a3a106bf73d138986a76ef6f785a060054e  TerrainDev-Titulo-v32x-lan.w3x
SUMS
$W mpq extract-all TerrainDev-Titulo-v32x.w3x -o $P/x > /dev/null || exit 1
for V in v32x v32x-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/v32y.py $P/x v32x/war3map.j $P/$d/v32y.j > $P/$d.txt || exit 1
  python3 -I scripts/v32y.py $P/x v32x-lan/war3map.j $P/$d/v32y-lan.j >> $P/$d.txt || exit 1
  python3 -I scripts/diag_v32y.py $P/$d/v32y.j $P/$d/v32y-diag.j v32y-diag >> $P/$d.txt || exit 1
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in v32y v32y-lan v32y-diag; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j
  $PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

for V in v32y v32y-lan v32y-diag; do
  case $V in v32y-lan) B=TerrainDev-Titulo-v32x-lan.w3x;; *) B=TerrainDev-Titulo-v32x.w3x;; esac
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
        filas.append((n, {'war3map.j': J, 'war3map.wts': WTS}.get(n.lower(), str(p))))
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
assert dif=={'war3map.j','war3map.wts'},dif
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if n.lower()!='(attributes)']
print('$V frente a v32x: sólo cambian j y wts')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v32y-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v32y-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v32y-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
