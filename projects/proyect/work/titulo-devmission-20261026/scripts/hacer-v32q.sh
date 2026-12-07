#!/bin/bash
# v32q (06/12/2026), sobre v32p: la Arena de Grom (terreno pegado en v32p) es el escenario 7, tras la Costa
# (0 1 2 3 6 7 4 5), con la raza 3 de criaturas de los Baldíos. Puntos: puntos_grom.py sobre el wpm y el doo de v32p;
# objetos e iconos de jefe: objetos_v32q.py; j: v32q.py sobre el j de v32p y el de v32p-lan. Terreno sin cambios.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32q-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
29c2414ad2f0e0c021e14f0cf5983e4104c8f4606cf10c80b93401a6cbb0f51b  TerrainDev-Titulo-v32p.w3x
a1655ae3411ba02a7585c701139ed0d6ab32bf7b5f39030bed78f0f9e5e8d069  TerrainDev-Titulo-v32p-lan.w3x
SUMS
(cd modelos/baldios-v32q && sha256sum -c --quiet SHA256SUMS) || { echo "modelos de los Baldíos distintos"; exit 1; }
for V in v32p v32p-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: el mapa no coincide con $V/war3map.j"; exit 1; }
done
$W mpq extract-all TerrainDev-Titulo-v32p.w3x -o $P/x > /dev/null || exit 1
X=$P/x; IC='UI\HealthBarsHorizontal'
mkdir -p $P/ico; cp "$X/UI/HealthBarsHorizontal/JefeIcono2.mdx" $P/ico/ || exit 1
# Puntos y objetos, dos veces.
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/puntos_grom.py $X/war3map.wpm $X/war3map.doo $P/$d/puntos.json > $P/$d/puntos.txt || exit 1
  python3 -I scripts/objetos_v32q.py $T/classic-assets/Units modelos/baldios-v32q $X/war3map.w3u $P/$d/war3map.w3u \
    $P/ico $X/war3map.imp $P/$d/war3map.imp $P/$d/rec > $P/$d/objetos.txt || exit 1
done
diff -r $P/a $P/b > /dev/null || { echo "puntos u objetos distintos en dos pasadas"; exit 1; }
A=$P/a; cat $A/puntos.txt $A/objetos.txt
N=v32q; mkdir -p $N $N-lan
cp $A/puntos.json $N/puntos-v32q.json; cp $A/rec/razas.json $N/razas-v32q.json
for V in $N $N-lan; do
  B=${V/v32q/v32p}
  python3 -I scripts/v32q.py $B/war3map.j $V/war3map.j $A/puntos.json $A/rec/razas.json > /dev/null || exit 1
  python3 -I scripts/v32q.py $B/war3map.j $P/dos.j $P/b/puntos.json $P/b/rec/razas.json > /dev/null && cmp -s $P/dos.j $V/war3map.j || { echo "$V: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $V/war3map.j" | tail -8; exit 1; }
done
# Miembros que cambian (los demás, tal cual de v32p) y los iconos de jefe que faltaban (35, 37, 39).
cat > $P/cambios.tsv <<EOF
war3map.w3u	$A/war3map.w3u
war3map.imp	$A/war3map.imp
EOF
for k in 0 1 2 3 4 5 6 7 8 9; do printf '%s\t%s\n' "$IC\\JefeIconoRaza3$k.mdx" "$A/rec/JefeIconoRaza3$k.mdx" >> $P/cambios.tsv; done
for V in $N $N-lan; do
  B=TerrainDev-Titulo-${V/v32q/v32p}.w3x; O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  python3 -I - $X $P/cambios.tsv "$PWD/$V/war3map.j" $P/$V.wts $P <<'EOF' || exit 1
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
assert sorted(nuevos) == ['UI\\HealthBarsHorizontal\\JefeIconoRaza3%d.mdx' % k for k in (5, 7, 9)], nuevos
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
cam={l.split('\t')[0].lower() for l in open('$P/cambios.tsv').read().splitlines()}|{'war3map.j','war3map.wts'}
nuevo={chr(92).join(['ui','healthbarshorizontal','jefeiconoraza3%d.mdx' % k]) for k in (5, 7, 9)}
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif==cam-nuevo,(sorted(dif^(cam-nuevo))[:10])
assert not [n for n in d['OnlyInA'] if n.lower()!='(attributes)'],d['OnlyInA']
assert {n.lower() for n in d['OnlyInB']}==nuevo,(d['OnlyInB'])
print('$V frente a v32p: cambian',len(dif),'y nuevo',len(nuevo))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  for f in war3map.w3u war3map.imp "$IC\\JefeIconoRaza35.mdx" "$IC\\JefeIconoRaza30.mdx"; do
    $W extract $O "$f" -o $P/re > /dev/null && cmp -s $P/re "$(grep -F "$f	" $P/cambios.tsv | cut -f2)" || { echo "$V: $f distinto al reextraer"; exit 1; }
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
