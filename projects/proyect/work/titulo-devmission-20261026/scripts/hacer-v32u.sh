#!/bin/bash
# v32u (06/12/2026), sobre v32t. Plan: Proyect/docs/planes/devmission-viaje-v32u.md.
# - Terreno definitivo de Leon (guardado de las 18:00) con los árboles de Altar y los puntos provisionales de la Torre
#   (puntos/Viaje-Puntos-v32u-b.w3x, viaje_b_v32u.py): w3e (16 tiles, 2 cliffs), wpm, doo, w3b y w3d con sus textos
#   (objetos_textos_v32u.py), límites del w3i e imp (terreno_v32u.py). Fuera los 45 BG_*.mdx; 39 importados nuevos.
# - Script (v32u.py): pantalla de listos sin negro (paso 0), arenas viejas desplazadas, escenarios 9-13 y Costa rehecha
#   con los puntos de puntos_v32u.py, viaje de 13, tramos generalizados, música 1..10.
# Variantes: normal y -lan. Sin argumento sólo prepara y comprueba (pJASS, dos pasadas, puntos); con «armar» crea los
# .w3x (regla «construir al final»: cuando Leon lo diga).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
SLK=$T/classic-assets/Units/DestructableData.slk
P=/tmp/claude-1000/v32u-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
149e199002407c5e8e7f74872bf7a6e80a2df5456bab08117d45ef33330713e8  TerrainDev-Titulo-v32t.w3x
50df55987a3a65ba8703ac804f0b601770df93eed4b76da1da6150f30dfcb5a7  TerrainDev-Titulo-v32t-lan.w3x
8d994e1abcb3d7baa08140d34886f1ea52764b8d36109eebf9af3bc156b6494e  puntos/Viaje-Puntos-v32u-b.w3x
SUMS
(cd puntos/guardado-viaje-1800 && sha256sum -c --quiet SHA256SUMS) || { echo "guardado de las 18:00 distinto"; exit 1; }
for V in v32t v32t-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: el mapa no coincide con $V/war3map.j"; exit 1; }
done
$W mpq extract-all TerrainDev-Titulo-v32t.w3x -o $P/x > /dev/null || exit 1
$W mpq extract-all puntos/Viaje-Puntos-v32u-b.w3x -o $P/b > /dev/null || exit 1
X=$P/x
# El terreno de v32u-b es el del guardado de las 18:00.
cmp -s $P/b/war3map.w3e puntos/guardado-viaje-1800/war3map.w3e && cmp -s $P/b/war3map.wpm puntos/guardado-viaje-1800/war3map.wpm \
  || { echo "v32u-b no lleva el terreno del guardado"; exit 1; }

# Dos pasadas de todo lo generado.
for d in a b; do
  python3 -I scripts/puntos_v32u.py $P/b puntos/viaje-zonas-v32u.json $SLK $P/$d-puntos.json 2> $P/$d-puntos.txt || exit 1
  python3 -I scripts/terreno_v32u.py $X $P/b $P/$d-ter > $P/$d-ter.txt || exit 1
  python3 -I scripts/objetos_textos_v32u.py $P/b $P/$d-ter >> $P/$d-ter.txt || exit 1
  for V in v32t v32t-lan; do
    python3 -I scripts/v32u.py $V/war3map.j $P/$d-$V.j $P/$d-puntos.json 2>> $P/$d-ter.txt || exit 1
  done
done
cmp -s $P/a-puntos.json $P/b-puntos.json && diff -r $P/a-ter $P/b-ter > /dev/null && cmp -s $P/a-v32t.j $P/b-v32t.j \
  && cmp -s $P/a-v32t-lan.j $P/b-v32t-lan.j && cmp -s $P/a-ter.txt $P/b-ter.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a-puntos.txt $P/a-ter.txt; A=$P/a-ter
N=v32u; mkdir -p $N $N-lan
cp $P/a-v32t.j $N/war3map.j; cp $P/a-v32t-lan.j $N-lan/war3map.j; cp $P/a-puntos.json $N/puntos-v32u.json
for V in $N $N-lan; do
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q '^Parse successful' || { echo "$V: pJASS"; exit 1; }
  echo "$V: pJASS correcto"
done
python3 -I scripts/revisar_puntos_v32u.py $A/war3map.w3e $A/war3map.wpm $N/war3map.j 0,1,2,3,4,5,6,7,9,10,11,12,13 | tee $P/revisar.txt
tail -1 $P/revisar.txt | grep -q 'fuera: 0$' || { echo "puntos sin paso o fuera de los límites"; exit 1; }
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

# ---- armar ----
cat > $P/cambios.tsv <<EOF
war3map.w3e	$A/war3map.w3e
war3map.wpm	$A/war3map.wpm
war3map.doo	$A/war3map.doo
war3map.w3i	$A/war3map.w3i
war3map.w3b	$A/war3map.w3b
war3map.w3d	$A/war3map.w3d
war3map.imp	$A/war3map.imp
EOF
while read -r m; do printf '%s\t%s\n' "$m" "$P/b/${m//\\//}" >> $P/cambios.tsv; done < $A/nuevos.txt
[ $(wc -l < $P/cambios.tsv) = 46 ] || { echo "cambios incompletos"; exit 1; }
for V in $N $N-lan; do
  B=TerrainDev-Titulo-${V/v32u/v32t}.w3x; O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  rm -rf -- $P/xb; $W mpq extract-all $B -o $P/xb > /dev/null || exit 1
  python3 -I - $P/xb $P/cambios.tsv "$PWD/$V/war3map.j" $P/$V.wts $P $A/quitados.txt <<'EOF' || exit 1
import sys
from pathlib import Path
x, cam, J, WTS, P, QU = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5]), Path(sys.argv[6])
cambios = dict(l.split('\t') for l in cam.read_text().splitlines())
cambios.update({'war3map.j': J, 'war3map.wts': WTS})
quitar = {l.lower() for l in QU.read_text().splitlines()}
low = {k.lower(): k for k in cambios}
filas, usados, fuera = [], set(), 0
for p in sorted(x.rglob('*')):
    if p.is_file():
        n = str(p.relative_to(x)).replace('/', '\\')
        if n in ('(attributes)', '(listfile)'):
            continue
        if n.lower() in quitar:
            fuera += 1
            continue
        if n.lower() in low:
            usados.add(low[n.lower()])
            filas.append((n, cambios[low[n.lower()]]))
        else:
            filas.append((n, str(p)))
assert fuera == 45, fuera
nuevos = [k for k in cambios if k not in usados]
assert len(nuevos) == 39, len(nuevos)
filas += [(k, cambios[k]) for k in nuevos]
assert all(Path(f[1]).is_file() for f in filas)
(P / 'listfile.txt').write_bytes(('\r\n'.join(f[0] for f in filas) + '\r\n').encode('latin-1'))
filas.append(('(listfile)', str(P / 'listfile.txt')))
(P / 'lista.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
print(sys.argv[3].split('/')[-2], 'miembros', len(filas) - 1, 'cambiados', len(usados), 'nuevos', len(nuevos), 'fuera', fuera)
EOF
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  [ "$(head -c 4 $P/c1.mpq)" = "MPQ$(printf '\x1a')" ] || { echo "$V: la reconstrucción no empieza por MPQ"; exit 1; }
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $V/war3map.j || { echo "$V: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
cam={l.split('\t')[0].lower() for l in open('$P/cambios.tsv').read().splitlines()}|{'war3map.wts','war3map.j'}
nuevo={l.strip().lower() for l in open('$A/nuevos.txt')}
quit={l.strip().lower() for l in open('$A/quitados.txt')}
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif==cam-nuevo,(sorted(dif^(cam-nuevo))[:10])
assert {n.lower() for n in d['OnlyInA'] if n.lower()!='(attributes)'}==quit,d['OnlyInA'][:5]
assert {n.lower() for n in d['OnlyInB']}==nuevo,(sorted({n.lower() for n in d['OnlyInB']}^nuevo)[:10])
print('$V frente a v32t: cambian',sorted(dif),'nuevos',len(nuevo),'fuera',len(quit))" || exit 1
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
