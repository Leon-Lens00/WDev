#!/bin/bash
# v32t (06/12/2026), sobre v32r (v32s se rehace entero): malla 480 x 480 con los recortes de Leon y cuatro arenas al
# oeste: Battlegrounds v0.12 (Reforged, girada), ESD 0.203 (Gabzo), Overcraft 2.1 y Altar's Rush v4 (terrenos_v32t.py;
# copias en puntos/*-terreno). Cambian w3e, wpm, doo, w3i, w3d (doodads Dg**/De**), imp y el nombre (wts); 45 modelos
# de Battlegrounds en war3mapImported\BG_*.mdx (modelos/terrenos-v32t/bg; el aserradero sin luz) y el brasero LObz sin
# luz con su ruta del juego (doodads_v32t.cjs). El j es el de v32r tal cual: las arenas aún no son escenarios.
# Variantes: normal y -lan.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32t-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
eb372af96ce45a7d7ee14a4c8006aad6cf2ad97adf152419f853f1294d565294  TerrainDev-Titulo-v32r.w3x
0b530616b69b17235c1ae5f7e7b195569716ae8b7b94a033c97796a40bb63e50  TerrainDev-Titulo-v32r-lan.w3x
SUMS
for d in overcraft-21-terreno altarsrush-v4-terreno battlegrounds-012-terreno esd-0203-terreno; do
  (cd puntos/$d && grep -v ORIGEN SHA256SUMS | sha256sum -c --quiet) || { echo "terreno $d distinto"; exit 1; }
done
(cd modelos/terrenos-v32t && grep -v ORIGEN SHA256SUMS | sha256sum -c --quiet) || { echo "modelos de v32t distintos"; exit 1; }
for V in v32r v32r-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: el mapa no coincide con $V/war3map.j"; exit 1; }
done
$W mpq extract-all TerrainDev-Titulo-v32r.w3x -o $P/x > /dev/null || exit 1
X=$P/x
for d in a b; do
  python3 -I scripts/terrenos_v32t.py $X puntos/overcraft-21-terreno puntos/altarsrush-v4-terreno \
    puntos/battlegrounds-012-terreno puntos/esd-0203-terreno $P/$d > $P/$d.txt || exit 1
  node scripts/doodads_v32t.cjs modelos/terrenos-v32t/bg/StromgardeLumberMill.mdx $P/$d/luz/StromgardeLumberMill.mdx \
    modelos/terrenos-v32t/juego/BrazierOmni.mdx $P/$d/luz/BrazierOmni.mdx >> $P/$d.txt || exit 1
  rm -f $P/$d/luz/*.mdl
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "terreno distinto en dos pasadas"; exit 1; }
cat $P/a.txt; A=$P/a
# Modelos importados: los que usa el recorte (importados.txt), todos en la copia y sin luz salvo el aserradero.
[ "$(sed 's/$/.mdx/' $A/importados.txt | sort)" = "$(ls modelos/terrenos-v32t/bg | sort)" ] || { echo "importados distintos de la copia"; exit 1; }
N=v32t; mkdir -p $N $N-lan
for V in $N $N-lan; do
  cp ${V/v32t/v32r}/war3map.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q '^Parse successful' || { echo "$V: pJASS"; exit 1; }
done
cat > $P/cambios.tsv <<EOF
war3map.w3e	$A/war3map.w3e
war3map.wpm	$A/war3map.wpm
war3map.doo	$A/war3map.doo
war3map.w3i	$A/war3map.w3i
war3map.w3d	$A/war3map.w3d
war3map.imp	$P/war3map.imp
Doodads\\LordaeronSummer\\Props\\BrazierOmni\\BrazierOmni.mdx	$A/luz/BrazierOmni.mdx
EOF
while read -r m; do
  f=$PWD/modelos/terrenos-v32t/bg/$m.mdx
  [ "$m" = StromgardeLumberMill ] && f=$A/luz/StromgardeLumberMill.mdx
  grep -qa LITE "$f" && { echo "$m con luz"; exit 1; }
  printf '%s\t%s\n' "war3mapImported\\BG_$m.mdx" "$f" >> $P/cambios.tsv
done < $A/importados.txt
[ $(wc -l < $P/cambios.tsv) = $((7 + $(wc -l < $A/importados.txt))) ] || { echo "cambios incompletos"; exit 1; }
# Lista de importados del editor (war3map.imp): los nuevos con ruta propia (13), como w3b_modos.py.
python3 -I - $X/war3map.imp $P/war3map.imp $P/cambios.tsv <<'EOF' || exit 1
import struct, sys
imp = open(sys.argv[1], 'rb').read()
iv, n = struct.unpack_from('<II', imp, 0)
assert iv == 1
i, nombres = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    nombres.append(imp[i + 1:j].decode('utf-8').lower())
    i = j + 1
assert i == len(imp)
nuevos = [l.split('\t')[0] for l in open(sys.argv[3]).read().splitlines() if '\\' in l.split('\t')[0]]
assert not [p for p in nuevos if p.lower() in nombres], 'ya estaba'
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p in nuevos)
open(sys.argv[2], 'wb').write(struct.pack('<II', 1, n + len(nuevos)) + imp[8:] + extra)
print('imp', n, '->', n + len(nuevos))
EOF
for V in $N $N-lan; do
  B=TerrainDev-Titulo-${V/v32t/v32r}.w3x; O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  rm -rf -- $P/xb; $W mpq extract-all $B -o $P/xb > /dev/null || exit 1
  python3 -I - $P/xb $P/cambios.tsv "$PWD/$V/war3map.j" $P/$V.wts $P <<'EOF' || exit 1
import sys
from pathlib import Path
x, cam, J, WTS, P = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5])
cambios = dict(l.split('\t') for l in cam.read_text().splitlines())
cambios.update({'war3map.j': J, 'war3map.wts': WTS})
low = {k.lower(): k for k in cambios}
filas, usados = [], set()
for p in sorted(x.rglob('*')):
    if p.is_file():
        n = str(p.relative_to(x)).replace('/', '\\')
        if n in ('(attributes)', '(listfile)'):
            continue
        if n.lower() in low:
            usados.add(low[n.lower()])
            filas.append((n, cambios[low[n.lower()]]))
        else:
            filas.append((n, str(p)))
nuevos = [k for k in cambios if k not in usados]
assert all(n.startswith('war3mapImported\\BG_') or n.startswith('Doodads\\') for n in nuevos), nuevos
filas += [(k, cambios[k]) for k in nuevos]
assert all(Path(f[1]).is_file() for f in filas)
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
print(sys.argv[3].split('/')[-2], 'miembros', len(filas) - 1, 'cambiados', len(usados), 'nuevos', len(nuevos))
EOF
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  [ "$(head -c 4 $P/c1.mpq)" = "MPQ$(printf '\x1a')" ] || { echo "$V: la reconstrucción no empieza por MPQ"; exit 1; }
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "$V: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
cam={l.split('\t')[0].lower() for l in open('$P/cambios.tsv').read().splitlines()}|{'war3map.wts'}
nuevo={n for n in cam if '\\\\' in n}
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif==cam-nuevo,(sorted(dif^(cam-nuevo))[:10])
assert not [n for n in d['OnlyInA'] if n.lower()!='(attributes)'],d['OnlyInA']
assert {n.lower() for n in d['OnlyInB']}==nuevo,(sorted({n.lower() for n in d['OnlyInB']}^nuevo)[:10])
print('$V frente a v32r: cambian',sorted(dif),'y nuevos',len(nuevo))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  while IFS=$'\t' read -r f src; do
    $W extract $O "$f" -o $P/re > /dev/null && cmp -s $P/re "$src" || { echo "$V: $f distinto al reextraer"; exit 1; }
  done < $P/cambios.tsv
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
