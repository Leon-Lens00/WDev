#!/bin/bash
# v32p (06/12/2026), sobre v32o: el terreno de ArenaGrom Fn2.7 (HikonoXVIII; copia en puntos/arenagrom-fn27-terreno)
# pegado al suroeste con el bioma de las ruinas (grom_pegar.py). Sólo cambian w3e, wpm, doo y el nombre (wts); el j es
# el de v32o tal cual: la arena aún no es un escenario. Variantes: normal y -lan, como v32o.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32p-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
ffad39a083db239d92ccd58bb13a41a0fbafd3ea5915cfb0c776e2a2b4759c23  TerrainDev-Titulo-v32o.w3x
83fa0f7a19d171db35b2885119298e53bc9c8fa9a3d91ef096d262177b85e535  TerrainDev-Titulo-v32o-lan.w3x
SUMS
(cd puntos/arenagrom-fn27-terreno && grep -v ORIGEN SHA256SUMS | sha256sum -c --quiet) || { echo "terreno de Grom distinto"; exit 1; }
for V in v32o v32o-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: el mapa no coincide con $V/war3map.j"; exit 1; }
done
$W mpq extract-all TerrainDev-Titulo-v32o.w3x -o $P/x > /dev/null || exit 1
X=$P/x
for d in a b; do
  python3 -I scripts/grom_pegar.py $X puntos/arenagrom-fn27-terreno $P/$d > $P/$d.txt || exit 1
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "terreno distinto en dos pasadas"; exit 1; }
cat $P/a.txt; A=$P/a
N=v32p; mkdir -p $N $N-lan
for V in $N $N-lan; do
  cp ${V/v32p/v32o}/war3map.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q '^Parse successful' || { echo "$V: pJASS"; exit 1; }
done
cat > $P/cambios.tsv <<EOF
war3map.w3e	$A/war3map.w3e
war3map.wpm	$A/war3map.wpm
war3map.doo	$A/war3map.doo
EOF
for V in $N $N-lan; do
  B=TerrainDev-Titulo-${V/v32p/v32o}.w3x; O=TerrainDev-Titulo-$V.w3x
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
assert usados == set(cambios), set(cambios) - usados
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
print(sys.argv[3].split('/')[-2], 'miembros', len(filas) - 1, 'cambiados', len(usados))
EOF
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  [ "$(head -c 4 $P/c1.mpq)" = "MPQ$(printf '\x1a')" ] || { echo "$V: la reconstrucción no empieza por MPQ"; exit 1; }
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "$V: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.w3e','war3map.wpm','war3map.doo','war3map.wts'},sorted(dif)
assert not [n for n in d['OnlyInA'] if n.lower()!='(attributes)'],d['OnlyInA']
assert not [n for n in d['OnlyInB'] if n.lower()!='(attributes)'],d['OnlyInB']
print('$V frente a v32o: cambian',sorted(dif))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  for f in war3map.w3e war3map.wpm war3map.doo; do
    $W extract $O $f -o $P/re > /dev/null && cmp -s $P/re $A/$f || { echo "$V: $f distinto al reextraer"; exit 1; }
  done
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
