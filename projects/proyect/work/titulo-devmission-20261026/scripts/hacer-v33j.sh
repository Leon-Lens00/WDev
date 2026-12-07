#!/bin/bash
# v33j (07/12/2026), sobre v33i: jefes de la presentación sin inclinación ('upjE'), subfusil +25 %, MVP 150/125/100,
# Entendido con depuración, misiones 8,5 s, jefes al vaciar la wave, refuerzos del jefe mueren con él, enemigos lejanos
# a 522, textura buena del Negro Cabeza (bloque 56 de pattack, «Fetish.blp»; v32v puso el 92, que no era suya).
# j: scripts/v33j.py; w3u: scripts/objetos_v33j.py; textura: unidades-v33j/FetishNegro.blp.
# Variantes: v33j, v33j-lan, v33j-mapa2 (desde la Ciudadela) y v33j-tienda (prueba: va directo a «Tus mejoras»).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33j-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
sha256sum -c --quiet <<SUMS || exit 1
a17f423fc4c01cddff3c889d000c348225ddb3752a636c50f086ddcadb7de95e  TerrainDev-Titulo-v33i.w3x
b230ed2c5095efe576d50e8a0233838e0c205662d7f775de69afc6896e9df2a5  TerrainDev-Titulo-v33i-lan.w3x
c0023d69e1eba9b335f888b94f14191f386c03e799c501a5693214274fff7232  TerrainDev-Titulo-v33i-mapa2.w3x
SUMS
(cd unidades-v33j && sha256sum -c --quiet SHA256SUMS) || exit 1
base() { case $1 in v33j-tienda) echo v33i;; *) echo ${1/v33j/v33i};; esac; }
VS="v33j v33j-lan v33j-mapa2 v33j-tienda"
for V in v33i v33i-lan v33i-mapa2; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  for V in $VS; do
    F=""; [ $V = v33j-tienda ] && F=--tienda
    python3 -I scripts/v33j.py $(base $V)/war3map.j $P/$d/$V.j $F >> $P/$d.txt || exit 1
  done
  $W extract TerrainDev-Titulo-v33i.w3x war3map.w3u -o $P/$d/in.w3u > /dev/null || exit 1
  python3 -I scripts/objetos_v33j.py $P/$d/in.w3u $P/$d/war3map.w3u >> $P/$d.txt || exit 1
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in $VS; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j
  $PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

mkdir -p $P/t1; cp $P/a/war3map.w3u $P/t1/; cp unidades-v33j/FetishNegro.blp $P/t1/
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
assert {'fetishnegro.blp', 'war3map.w3u'} <= {f[0].lower() for f in filas}
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
PY
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "$V: reextracción del j distinta"; exit 1; }
  $W extract $O FetishNegro.blp -o $P/re2 > /dev/null && cmp -s $P/re2 unidades-v33j/FetishNegro.blp || { echo "$V: textura distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3map.w3u','fetishnegro.blp'},dif
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if n.lower()!='(attributes)']
print('$V: cambian j, wts, w3u y FetishNegro.blp')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33j-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33j-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33j-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
