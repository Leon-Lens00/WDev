#!/bin/bash
# v33d (07/12/2026), sobre v33c (scripts/v33d.py): sin la precarga de jefes por efecto al empezar cada wave (cierre de
# todos los clientes al empezar la wave 1 del mapa 2). Sólo cambian war3map.j y wts.
# Variantes: v33d y v33d-lan; pruebas desde el mapa 2 (Ciudadela): v33d-mapa2-nofix (sin arreglo, para reproducir),
# v33d-mapa2 (con arreglo) y v33d-mapa2-sinbra (con arreglo y sin las variantes brasileñas).
# Informe: Proyect/informes/errores/2026-12-06-212000-devmission-v32w-cierre-al-cargar.md.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33d-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
sha256sum -c --quiet <<SUMS || exit 1
79f9ba43709edd9e740ce93ff89a9641f31a02bd3ef49fba03e5814bf3c99968  TerrainDev-Titulo-v33c.w3x
b5d591fca68174cd58ae651b6a3c43752531568629dcac9b39ba53010e4c6940  TerrainDev-Titulo-v33c-lan.w3x
SUMS
for V in v33c v33c-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/v33d.py v33c/war3map.j $P/$d/v33d.j > $P/$d.txt || exit 1
  python3 -I scripts/v33d.py v33c-lan/war3map.j $P/$d/v33d-lan.j >> $P/$d.txt || exit 1
  python3 -I scripts/v33d.py v33c/war3map.j $P/$d/v33d-mapa2-nofix.j mapa2 nofix >> $P/$d.txt || exit 1
  python3 -I scripts/v33d.py v33c/war3map.j $P/$d/v33d-mapa2.j mapa2 >> $P/$d.txt || exit 1
  python3 -I scripts/v33d.py v33c/war3map.j $P/$d/v33d-mapa2-sinbra.j mapa2 sinbra >> $P/$d.txt || exit 1
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in v33d v33d-lan v33d-mapa2-nofix v33d-mapa2 v33d-mapa2-sinbra; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j
  $PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

for V in v33d v33d-lan v33d-mapa2-nofix v33d-mapa2 v33d-mapa2-sinbra; do
  case $V in v33d-lan) B=TerrainDev-Titulo-v33c-lan.w3x;; *) B=TerrainDev-Titulo-v33c.w3x;; esac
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
print('$V frente a v33c: sólo cambian j y wts')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33d-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33d-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33d-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
