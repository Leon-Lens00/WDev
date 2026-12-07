#!/bin/bash
# v33l (07/12/2026), sobre v33k: vuelven war3mapImported\TitleHit.blp (placas de clic: sin ella no se podía pulsar
# Entendido) y YtxChillStar.blp (efectos de Yetix), que quitó la limpieza de v32n; se toman de v32m. j: scripts/v33l.py
# (fuera el aviso «Clic en zona»). Variantes: v33l, v33l-lan, v33l-mapa2 y v33l-tienda.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33l-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
sha256sum -c --quiet <<SUMS || exit 1
34faf4bb5367f519a97b4121f1dbdbd9edebff3874f3683985aab8c21d55beb2  TerrainDev-Titulo-v33k.w3x
d080a40ea21f6e3e23c9ea22f51631c29bfdf4025d161b481ffa8f38e23af9f8  TerrainDev-Titulo-v33k-lan.w3x
92439241b4947fc09c0ca6c076e46114fa3601d87342a6908f2e753508f390e7  TerrainDev-Titulo-v33k-mapa2.w3x
0261d694b08ada5a739b93ce0cd644f5166b4c1adfaea368990be0a2ce41ab25  TerrainDev-Titulo-v33k-tienda.w3x
SUMS
base() { echo ${1/v33l/v33k}; }
VS="v33l v33l-lan v33l-mapa2 v33l-tienda"
for V in v33k v33k-lan v33k-mapa2 v33k-tienda; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  for V in $VS; do
    python3 -I scripts/v33l.py $(base $V)/war3map.j $P/$d/$V.j >> $P/$d.txt || exit 1
  done
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt
for V in $VS; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j
  $PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

mkdir -p $P/t1/war3mapImported; $W mpq extract-all TerrainDev-Titulo-v32m.w3x -o $P/m > /dev/null || exit 1
for f in TitleHit.blp YtxChillStar.blp; do cp $P/m/war3mapImported/$f $P/t1/war3mapImported/; done
(cd $P/t1 && sha256sum -c --quiet) <<SUMS2 || exit 1
$(cd $P/m && sha256sum war3mapImported/TitleHit.blp war3mapImported/YtxChillStar.blp)
SUMS2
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
nuevos = [('war3mapImported\\' + f.name, str(f)) for f in sorted((P / 't1' / 'war3mapImported').iterdir())]
filas = []
for p in sorted(x.rglob('*')):
    if p.is_file():
        n = str(p.relative_to(x)).replace('/', '\\')
        if n in ('(attributes)', '(listfile)'):
            continue
        filas.append((n, {'war3map.j': J, 'war3map.wts': WTS}.get(n.lower(), str(p))))
assert not {a.lower() for a, _ in nuevos} & {f[0].lower() for f in filas}
filas += nuevos
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
PY
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "$V: reextracción del j distinta"; exit 1; }
  $W extract $O 'war3mapImported\TitleHit.blp' -o $P/re2 > /dev/null && cmp -s $P/re2 $P/t1/war3mapImported/TitleHit.blp || { echo "$V: TitleHit distinto"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'},dif
assert not [n for n in d['OnlyInA'] if n.lower()!='(attributes)'],d['OnlyInA']
assert {n.lower() for n in d['OnlyInB']}-{'(attributes)'}=={'war3mapimported\\\\titlehit.blp','war3mapimported\\\\ytxchillstar.blp'},d['OnlyInB']
print('$V: cambian j y wts; vuelven TitleHit.blp y YtxChillStar.blp')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33l-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33l-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33l-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
