#!/bin/bash
# v33i (07/12/2026), sobre v33h: todo el mapa sube 2048 (16 casillas) en la malla ampliada por Leon (481×481,
# puntos/Viaje-Puntos-v33f-sin-decorado.w3x). j: scripts/v33i.py; terreno: scripts/desplazar_v33i.py.
# Variantes: v33i, v33i-lan y v33i-mapa2 (prueba desde la Ciudadela).
# Informe: Proyect/informes/errores/resueltos/2026-12-07-010000-devmission-v33c-cierre-wave1-mapa2.md.
# Informe: Proyect/informes/errores/2026-12-06-212000-devmission-v32w-cierre-al-cargar.md.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33i-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
sha256sum -c --quiet <<SUMS || exit 1
9a18f17f7df0022f9988b3be0ab84570f5790b4e7e7b6c7afd1889f1aa07e77c  TerrainDev-Titulo-v33h.w3x
1ba1623c7b100f320d0e5dfe6b33be4c4fcd61ac633a2229b515a127555e2ee8  TerrainDev-Titulo-v33h-lan.w3x
0d2c2ab2f5c1c95fdff2b45945edcaa747e791b89675357d5df0381b72e8536b  TerrainDev-Titulo-v33h-mapa2.w3x
SUMS
for V in v33h v33h-lan v33h-mapa2; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/v33i.py v33h/war3map.j $P/$d/v33i.j > $P/$d.txt || exit 1
  python3 -I scripts/v33i.py v33h-lan/war3map.j $P/$d/v33i-lan.j >> $P/$d.txt || exit 1
  python3 -I scripts/v33i.py v33h-mapa2/war3map.j $P/$d/v33i-mapa2.j >> $P/$d.txt || exit 1
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in v33i v33i-lan v33i-mapa2; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j
  $PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

LEON=puntos/Viaje-Puntos-v33f-sin-decorado.w3x
echo "7be45fd4faeeb6babb05c14f736b96d966c4b3615cdb1b9e4ac9482c005f364d  $LEON" | sha256sum -c --quiet || exit 1
$W extract $LEON war3map.w3e -o $P/leon.w3e > /dev/null && $W extract $LEON war3map.w3i -o $P/leon.w3i > /dev/null || exit 1
for V in v33i v33i-lan v33i-mapa2; do
  B=TerrainDev-Titulo-${V/v33i/v33h}.w3x
  O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/out.wts $V || exit 1
  rm -rf -- $P/xb $P/t1 $P/t2; $W mpq extract-all $B -o $P/xb > /dev/null || exit 1
  python3 -I scripts/desplazar_v33i.py $P/xb $P/leon.w3e $P/leon.w3i $P/t1 2048 --recortar || exit 1
  python3 -I scripts/desplazar_v33i.py $P/xb $P/leon.w3e $P/leon.w3i $P/t2 2048 --recortar > /dev/null || exit 1
  diff -r $P/t1 $P/t2 > /dev/null || { echo "terreno: dos pasadas distintas"; exit 1; }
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
        T1 = P / 't1'
        terr = {f.name.lower(): str(f) for f in T1.iterdir()}
        filas.append((n, {'war3map.j': J, 'war3map.wts': WTS, **terr}.get(n.lower(), str(p))))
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
assert dif=={'war3map.j','war3map.wts','war3map.w3e','war3map.wpm','war3map.doo','war3mapunits.doo','war3map.w3r','war3map.w3i'},dif
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if n.lower()!='(attributes)']
print('$V frente a v33h: cambian j, wts y terreno')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33i-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33i-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33i-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
