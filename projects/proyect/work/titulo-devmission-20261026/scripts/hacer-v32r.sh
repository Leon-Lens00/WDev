#!/bin/bash
# v32r (06/12/2026), sobre v32q: élites y jefes propios por tipo como VP en Grom (raza 3) y la arena marina (raza 1),
# élite 0 de VP (diablillo) y jefe 7 de Gold Port (Caballero dragón), con modelos de Altar's Rush v4 y Overcraft 2.1
# (copias en modelos/oleadas-v32r/importados) y del juego. Objetos e iconos: objetos_v32r.py; j: v32r.py.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32r-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
4c3635d173b7cf7c6c6beb27b810446c63a5641df9f49845a93807d2a2229f61  TerrainDev-Titulo-v32q.w3x
aa8655791bf53e2a64059de2ff479ce5b7cd852ea1edd001eed055508e778e60  TerrainDev-Titulo-v32q-lan.w3x
SUMS
(cd modelos/oleadas-v32r && grep -v ORIGEN SHA256SUMS | sha256sum -c --quiet) || { echo "modelos de v32r distintos"; exit 1; }
for V in v32q v32q-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: el mapa no coincide con $V/war3map.j"; exit 1; }
done
$W mpq extract-all TerrainDev-Titulo-v32q.w3x -o $P/x > /dev/null || exit 1
X=$P/x; IC='UI\HealthBarsHorizontal'
mkdir -p $P/ico; cp "$X/UI/HealthBarsHorizontal/JefeIcono2.mdx" $P/ico/ || exit 1
# Objetos, dos veces.
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/objetos_v32r.py $T/classic-assets/Units modelos/oleadas-v32r $X/war3map.w3u $P/$d/war3map.w3u \
    $P/ico $X/war3map.imp $P/$d/war3map.imp $P/$d/rec > $P/$d/objetos.txt || exit 1
done
diff -r $P/a $P/b > /dev/null || { echo "objetos distintos en dos pasadas"; exit 1; }
A=$P/a; cat $A/objetos.txt
N=v32r; mkdir -p $N $N-lan
cp $A/rec/razas.json $N/razas-v32r.json
for V in $N $N-lan; do
  B=${V/v32r/v32q}
  python3 -I scripts/v32r.py $B/war3map.j $V/war3map.j $A/rec/razas.json > /dev/null || exit 1
  python3 -I scripts/v32r.py $B/war3map.j $P/dos.j $P/b/rec/razas.json > /dev/null && cmp -s $P/dos.j $V/war3map.j || { echo "$V: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $V/war3map.j" | tail -8; exit 1; }
done
# Miembros que cambian (los demás, tal cual de v32q): objetos, 19 iconos de jefe y los modelos importados nuevos.
cat > $P/cambios.tsv <<EOF
war3map.w3u	$A/war3map.w3u
war3map.imp	$A/war3map.imp
EOF
# Iconos de jefe: sólo los que cambian (el 30 y el 38 conservan el icono que ya tenían).
for f in $A/rec/JefeIconoRaza*.mdx; do
  cmp -s "$f" "$X/UI/HealthBarsHorizontal/${f##*/}" || printf '%s\t%s\n' "$IC\\${f##*/}" "$f" >> $P/cambios.tsv
done
for f in modelos/oleadas-v32r/importados/*.mdx; do printf '%s\t%s\n' "war3mapImported\\${f##*/}" "$PWD/$f" >> $P/cambios.tsv; done
printf '%s\t%s\n' "Imp_GhoulVersion.blp" "$PWD/modelos/oleadas-v32r/importados/Imp_GhoulVersion.blp" >> $P/cambios.tsv
[ $(wc -l < $P/cambios.tsv) = 31 ] || { echo "cambios incompletos"; exit 1; }
for V in $N $N-lan; do
  B=TerrainDev-Titulo-${V/v32r/v32q}.w3x; O=TerrainDev-Titulo-$V.w3x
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
assert len(nuevos) == 10 and all(n.startswith('war3mapImported') or n == 'Imp_GhoulVersion.blp' for n in nuevos), nuevos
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
nuevo={n for n in cam if n.startswith('war3mapimported') or n=='imp_ghoulversion.blp'}
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif==cam-nuevo,(sorted(dif^(cam-nuevo))[:10])
assert not [n for n in d['OnlyInA'] if n.lower()!='(attributes)'],d['OnlyInA']
assert {n.lower() for n in d['OnlyInB']}==nuevo,(d['OnlyInB'])
print('$V frente a v32q: cambian',len(dif),'y nuevo',len(nuevo))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  for f in war3map.w3u war3map.imp "$IC\\JefeIconoRaza07.mdx" "war3mapImported\\Davion.mdx" Imp_GhoulVersion.blp; do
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
