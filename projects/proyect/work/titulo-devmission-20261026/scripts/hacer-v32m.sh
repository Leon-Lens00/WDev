#!/bin/bash
# v32m (05/12/2026): v32l sin la Costa del Caribe ni la plantilla Zandalari (selva y templo): terreno, decorado, tipos
# propios e imports que sólo usaban (terreno_v32m.py) y Rush 0 1 2 3 4 5 con el campo de Yetix de final (v32m.py).
# El archivo se crea de nuevo con mpq_crear.py (quitar 276 archivos con mpq remove sería muy lento), se reconstruye con
# wc3ctl y lleva la cabecera HM3W de v32l.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32m-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
N=v32m; mkdir -p $N $N-lan
$W mpq bytes-diff TerrainDev-Titulo-v32l.w3x TerrainDev-Titulo-v32l-lan.w3x --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif<={'war3map.j','war3map.wts'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])" || { echo "v32l-lan: difiere en más que j y wts"; exit 1; }
for V in v32l v32l-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: el mapa no coincide con $V/war3map.j"; exit 1; }
done
python3 -I scripts/v32m.py v32l/war3map.j $N/war3map.j || exit 1
python3 -I scripts/v32m.py v32l/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
python3 -I scripts/v32m.py v32l-lan/war3map.j $N-lan/war3map.j || exit 1
for j in $N/war3map.j $N-lan/war3map.j; do
  bash -c "$PJ $j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $j" | tail -8; exit 1; }
done
$W mpq extract-all TerrainDev-Titulo-v32l.w3x -o $P/x > /dev/null || exit 1
python3 -I scripts/terreno_v32m.py $P/x $N/war3map.j $P/r || exit 1
python3 -I scripts/terreno_v32m.py $P/x $N/war3map.j $P/r2 > /dev/null || exit 1
diff -rq $P/r $P/r2 > /dev/null || { echo "terreno distinto en dos pasadas"; exit 1; }
cp $P/r/manifiesto.json $N-manifiesto.json
for V in $N $N-lan; do
  B=TerrainDev-Titulo-${V/v32m/v32l}.w3x; O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  python3 -I - $P $V "$PWD/$V/war3map.j" <<'EOF' || exit 1
import json, sys
from pathlib import Path
P, V, J = Path(sys.argv[1]), sys.argv[2], sys.argv[3]; x = P / 'x'
m = json.loads((P / 'r/manifiesto.json').read_text())
q = {n.lower() for n in m['quitar']}; rep = set(m['reemplazar'])
filas = []
for p in sorted(x.rglob('*')):
    if p.is_file():
        n = str(p.relative_to(x)).replace('/', '\\')
        if n in ('(attributes)', '(listfile)', 'war3map.j', 'war3map.wts') or n.lower() in q:
            continue
        filas.append((n, str(P / 'r/archivos' / n) if n in rep else str(p)))
assert len(filas) + len(q) + 4 == sum(1 for p in x.rglob('*') if p.is_file()), 'cuenta'
assert rep <= {f[0] for f in filas}
filas += [('war3map.j', J), ('war3map.wts', str(P / (V + '.wts')))]
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
print(V, 'quedan', len(filas) - 1, 'quitados', len(q), 'reemplazados', len(rep))
EOF
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  [ "$(head -c 4 $P/c1.mpq)" = "MPQ$(printf '\x1a')" ] || { echo "$V: la reconstrucción no empieza por MPQ"; exit 1; }
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "$V: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
m=json.load(open('$P/r/manifiesto.json'))
poner=set(m['reemplazar'])|{'war3map.j','war3map.wts'}
quitar={n.lower() for n in m['quitar']}
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif==poner,(sorted(dif^poner)[:10])
falta={n.lower() for n in d['OnlyInA']}-{'(attributes)'}
assert falta==quitar and d['OnlyInB']==[],(sorted(falta^quitar)[:10],d['OnlyInB'])
print('$V frente a la base: cambian',len(dif),'y faltan',len(falta),'(todos los quitados)')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  $W mpq-hash $O | tail -1
  ls -l $B $O | awk '{print $5, $9}'
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-$N-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-$N-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $N-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' $N-lan/map.cfg
rm -rf -- $P
echo salida 0
