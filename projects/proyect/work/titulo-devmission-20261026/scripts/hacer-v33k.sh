#!/bin/bash
# v33k (07/12/2026), sobre v33j: comunes ('zb') y élites ('zx') con el modelo del jefe de su tipo en las razas que no los
# tenían (48 jefes), desde la wave en que sale ese jefe. j: scripts/v33k.py; w3u: scripts/objetos_v33k.py (datos en
# v33k-jefes.json). Variantes: v33k, v33k-lan, v33k-mapa2 y v33k-tienda (prueba de la tienda, como v33j-tienda).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33k-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
sha256sum -c --quiet <<SUMS || exit 1
43191160d24d22d8cc2ebc116c5b6c0053634c88bcd1dc02008e24860ea22f5a  TerrainDev-Titulo-v33j-lan.w3x
5e54d90f64767d2c3279c6045c9a25fa8a778b4f9bc48df72cd6e68a4b96ef99  TerrainDev-Titulo-v33j-mapa2.w3x
2f5b0ec9b4c6fb1ad23f4325b78509b19f11bedeaf45cd4766d33a34941ae79c  TerrainDev-Titulo-v33j-tienda.w3x
7c46df29542719d28062842284dc41aaf7bff8dd4bb85e6caa7c3c4739a16625  TerrainDev-Titulo-v33j.w3x
SUMS
base() { echo ${1/v33k/v33j}; }
VS="v33k v33k-lan v33k-mapa2 v33k-tienda"
for V in v33j v33j-lan v33j-mapa2 v33j-tienda; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  $W extract TerrainDev-Titulo-v33j.w3x war3map.w3u -o $P/$d/in.w3u > /dev/null || exit 1
  python3 -I scripts/objetos_v33k.py $P/$d/in.w3u $P/$d/war3map.w3u $P/$d/k.json $T/classic-assets/Units/UnitWeapons.slk >> $P/$d.txt || exit 1
  for V in $VS; do
    python3 -I scripts/v33k.py $(base $V)/war3map.j $P/$d/$V.j $P/$d/k.json >> $P/$d.txt || exit 1
  done
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in $VS; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j
  $PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

mkdir -p $P/t1; cp $P/a/war3map.w3u $P/t1/; cp $P/a/k.json v33k-jefes.json
for V in $VS; do
  B=TerrainDev-Titulo-$(base $V).w3x
  O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/out.wts $V || exit 1
  rm -rf -- $P/xb; $W mpq extract-all $B -o $P/xb > /dev/null || exit 1
  python3 -I - $P/xb "$PWD/$V/war3map.j" $P/out.wts $P <<'PY' || exit 1
import sys
from pathlib import Path
x, J, WTS, P = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
otros = {f.name.lower(): str(f) for f in (P / 't1').iterdir()}
filas = []
for p in sorted(x.rglob('*')):
    if p.is_file():
        n = str(p.relative_to(x)).replace('/', '\\')
        if n in ('(attributes)', '(listfile)'):
            continue
        filas.append((n, {'war3map.j': J, 'war3map.wts': WTS, **otros}.get(n.lower(), str(p))))
assert 'war3map.w3u' in {f[0].lower() for f in filas}
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
PY
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "$V: reextracción del j distinta"; exit 1; }
  $W extract $O war3map.w3u -o $P/re2 > /dev/null && cmp -s $P/re2 $P/a/war3map.w3u || { echo "$V: w3u distinto"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3map.w3u'},dif
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if n.lower()!='(attributes)']
print('$V: cambian j, wts y w3u')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33k-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33k-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33k-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
