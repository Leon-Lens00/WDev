#!/bin/bash
# v33e (07/12/2026), sobre v33d (scripts/v33e.py): la interfaz nunca se coloca fuera del mapa (cierre al bajar al sur
# de la Ciudadela, VP, Grom y Torre: el ojo de la cámara queda al sur del héroe y SetUnitX fuera del mundo cierra).
# Variantes: v33e, v33e-lan y v33e-mapa2 (prueba desde la Ciudadela).
# Informe: Proyect/informes/errores/resueltos/2026-12-07-010000-devmission-v33c-cierre-wave1-mapa2.md.
# Informe: Proyect/informes/errores/2026-12-06-212000-devmission-v32w-cierre-al-cargar.md.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33e-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
sha256sum -c --quiet <<SUMS || exit 1
ee54efffc1aac15b413d0a62c5107c297d134845446b20f54dca3b75fd823cca  TerrainDev-Titulo-v33d.w3x
cc79e76d29b30563f4d2f848df27286fed7d71a9211ec981685ff4a1fbd05d3d  TerrainDev-Titulo-v33d-lan.w3x
d699be05d94f61c1a1768e2bdc4d9e596e6fe0d1ab2e80cc25740c858768a29f  TerrainDev-Titulo-v33d-mapa2.w3x
SUMS
for V in v33d v33d-lan v33d-mapa2; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/v33e.py v33d/war3map.j $P/$d/v33e.j > $P/$d.txt || exit 1
  python3 -I scripts/v33e.py v33d-lan/war3map.j $P/$d/v33e-lan.j >> $P/$d.txt || exit 1
  python3 -I scripts/v33e.py v33d-mapa2/war3map.j $P/$d/v33e-mapa2.j >> $P/$d.txt || exit 1
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in v33e v33e-lan v33e-mapa2; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j
  $PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

for V in v33e v33e-lan v33e-mapa2; do
  B=TerrainDev-Titulo-${V/v33e/v33d}.w3x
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
print('$V frente a v33d: sólo cambian j y wts')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33e-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33e-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33e-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
