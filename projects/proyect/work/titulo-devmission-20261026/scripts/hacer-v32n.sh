#!/bin/bash
# v32n (06/12/2026): v32m sólo Rush y aligerado. Cadena del j: rush_v32n -> precarga_v32n -> dialogo_v32n ->
# hud_muerto_v32n -> esferas_fx_v32n. Archivos: archivos_v32n.py (quita, recodifica, añade Esf*.mdx y poda objetos con
# el j final). La poda de objetos y la precarga dependen una de otra: se itera hasta que j y manifiesto no cambian.
# Variantes: normal y -lan (desde v32m-lan). El archivo se crea con mpq_crear.py y wc3ctl, cabecera HM3W de v32m.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32n-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
N=v32n; mkdir -p $N $N-lan
for V in v32m v32m-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: el mapa no coincide con $V/war3map.j"; exit 1; }
done
$W mpq extract-all TerrainDev-Titulo-v32m.w3x -o $P/x > /dev/null || exit 1

cadena() {  # J_BASE MANIFIESTO SALIDA
  python3 -I scripts/rush_v32n.py $1 $P/c-r.j > /dev/null || return 1
  python3 -I scripts/precarga_v32n.py $P/c-r.j $P/c-p.j $2 > /dev/null || return 1
  python3 -I scripts/dialogo_v32n.py $P/c-p.j $P/c-d.j > /dev/null || return 1
  python3 -I scripts/hud_muerto_v32n.py $P/c-d.j $P/c-h.j > /dev/null || return 1
  python3 -I scripts/esferas_fx_v32n.py $P/c-h.j $3 > /dev/null || return 1
}
# Archivos del normal: primero sin poda de objetos, luego con el j final hasta punto fijo.
python3 -I scripts/rush_v32n.py v32m/war3map.j $P/r.j > /dev/null || exit 1
python3 -I scripts/archivos_v32n.py $P/x $P/r.j $P/a0 > /dev/null || exit 1
cadena v32m/war3map.j $P/a0/manifiesto.json $P/g0.j || exit 1
i=0
while :; do
  i=$((i + 1)); [ $i -gt 4 ] && { echo "sin punto fijo"; exit 1; }
  python3 -I scripts/archivos_v32n.py $P/x $P/r.j $P/a$i $P/g$((i - 1)).j > /dev/null || exit 1
  cadena v32m/war3map.j $P/a$i/manifiesto.json $P/g$i.j || exit 1
  cmp -s $P/g$i.j $P/g$((i - 1)).j && [ $i -gt 1 ] && cmp -s $P/a$i/manifiesto.json $P/a$((i - 1))/manifiesto.json && break
done
A=$P/a$i; cp $P/g$i.j $N/war3map.j
# Segunda pasada completa: mismos archivos y mismo j.
python3 -I scripts/archivos_v32n.py $P/x $P/r.j $P/dos $N/war3map.j > /dev/null || exit 1
diff -rq $A $P/dos > /dev/null || { echo "archivos distintos en dos pasadas"; exit 1; }
cadena v32m/war3map.j $A/manifiesto.json $P/dos.j && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
cadena v32m-lan/war3map.j $A/manifiesto.json $N-lan/war3map.j || exit 1
# El j de LAN no debe conservar objetos que la poda quitó con el j normal.
python3 -I scripts/archivos_v32n.py $P/x $P/r.j $P/lanobj $N-lan/war3map.j > /dev/null || exit 1
cmp -s $P/lanobj/manifiesto.json $A/manifiesto.json || { echo "la LAN necesita otros objetos"; exit 1; }
for j in $N/war3map.j $N-lan/war3map.j; do
  bash -c "$PJ $j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $j" | tail -8; exit 1; }
done
cp $A/manifiesto.json $N-manifiesto.json
for V in $N $N-lan; do
  B=TerrainDev-Titulo-${V/v32n/v32m}.w3x; O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  python3 -I - $P $A $V "$PWD/$V/war3map.j" <<'EOF' || exit 1
import json, sys
from pathlib import Path
P, A, V, J = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]; x = P / 'x'
m = json.loads((A / 'manifiesto.json').read_text())
q = {n.lower() for n in m['quitar']}; rep = {n.lower(): n for n in m['reemplazar']}; ag = {n.lower() for n in m['agregar']}
filas = []
for p in sorted(x.rglob('*')):
    if p.is_file():
        n = str(p.relative_to(x)).replace('/', '\\')
        if n in ('(attributes)', '(listfile)', 'war3map.j', 'war3map.wts') or n.lower() in q:
            continue
        filas.append((n, str(A / 'archivos' / rep[n.lower()].replace('\\', '/')) if n.lower() in rep else str(p)))
assert len(filas) + len(q) + 4 == sum(1 for p in x.rglob('*') if p.is_file()), 'cuenta'
for n in m['agregar']:
    filas.append((n, str(A / 'archivos' / n.replace('\\', '/'))))
assert set(rep) <= {f[0].lower() for f in filas}, sorted(set(rep) - {f[0].lower() for f in filas})[:5]
assert all(Path(f[1]).is_file() for f in filas)
filas += [('war3map.j', J), ('war3map.wts', str(P / (V + '.wts')))]
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
print(V, 'quedan', len(filas) - 1, 'quitados', len(q), 'reemplazados', len(rep), 'nuevos', len(ag))
EOF
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  [ "$(head -c 4 $P/c1.mpq)" = "MPQ$(printf '\x1a')" ] || { echo "$V: la reconstrucción no empieza por MPQ"; exit 1; }
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "$V: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
m=json.load(open('$A/manifiesto.json'))
ag={n.lower() for n in m['agregar']}
poner={n.lower() for n in m['reemplazar']}-ag|{'war3map.j','war3map.wts'}
quitar={n.lower() for n in m['quitar']}
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif==poner,(sorted(dif^poner)[:10])
falta={n.lower() for n in d['OnlyInA']}-{'(attributes)'}
assert falta==quitar,(sorted(falta^quitar)[:10])
assert {n.lower() for n in d['OnlyInB']}==ag,(d['OnlyInB'])
print('$V frente a v32m: cambian',len(dif),', faltan',len(falta),'(todos los quitados) y nuevos',len(ag))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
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
