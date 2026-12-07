#!/bin/bash
# v32v (06/12/2026), sobre v32u. Plan: Proyect/docs/planes/devmission-viaje-v32u.md, «v32v».
# - Objetos (objetos_v32v.py): razas 9 Overcraft, 10 'A' ESD, 11 'B' Panda Wars, 12 'C' Sanctuary; Altar (4) sin
#   dinosaurios en los tipos 0 1 3 7 9 e Illidan jefe 9; Ciudad (6) con brasileños como variantes y jefes Negro Cabeza
#   (8) y Brazilian (9); variantes 'zv'/'zw' de comunes y élites; iconos de barra JefeIconoRaza*.
# - Script (v32v.py): ids de raza con letra, variantes mezcladas, voces de los brasileños.
# - Importados: 3 modelos de Panda Wars/Hive (unidades-v32v), brasileños (unidades-v32v/brasil, brasil_v32v.py).
# Variantes: normal y -lan. Sin argumento sólo prepara y comprueba (pJASS, dos pasadas); con «armar» crea los .w3x.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v32v-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
8b1f795c049de0a5468ba24b6c1d6426b0e9e6d7a63826a1b03c2ee2e78caeb5  TerrainDev-Titulo-v32u.w3x
d26f6230c4bdbf0bef4d94aff022f8aec6c84e771bc1b8df89c06bf23b062925  TerrainDev-Titulo-v32u-lan.w3x
SUMS
(cd unidades-v32v/brasil && sha256sum -c --quiet SHA256SUMS) || { echo "brasileños distintos"; exit 1; }
(cd modelos/razas-v32v && sha256sum -c --quiet SHA256SUMS) || { echo "modelos de medida distintos"; exit 1; }
for V in v32u v32u-lan; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: el mapa no coincide con $V/war3map.j"; exit 1; }
done
$W mpq extract-all TerrainDev-Titulo-v32u.w3x -o $P/x > /dev/null || exit 1
X=$P/x
for f in war3map.w3u war3map.imp; do
  $W extract TerrainDev-Titulo-v32u-lan.w3x $f -o $P/lan-$f > /dev/null && cmp -s $P/lan-$f $X/$f || { echo "v32u-lan: $f distinto"; exit 1; }
done
mkdir -p $P/ico; cp $X/UI/HealthBarsHorizontal/JefeIcono2.mdx $P/ico/

# Dos pasadas.
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/objetos_v32v.py $T/classic-assets/Units modelos/razas-v32v $X/war3map.w3u $P/$d/war3map.w3u \
    $P/ico $X/war3map.imp $P/$d/war3map.imp $P/$d/rec > $P/$d.txt || exit 1
  for V in v32u v32u-lan; do
    python3 -I scripts/v32v.py $V/war3map.j $P/$d/$V.j $P/$d/rec/razas.json >> $P/$d.txt || exit 1
  done
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
cat $P/a.txt; A=$P/a
N=v32v; mkdir -p $N $N-lan
cp $A/v32u.j $N/war3map.j; cp $A/v32u-lan.j $N-lan/war3map.j; cp $A/rec/razas.json $N/razas-v32v.json
for V in $N $N-lan; do
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q '^Parse successful' || { echo "$V: pJASS"; exit 1; }
  echo "$V: pJASS correcto"
done
# Cada id nuevo que pide el j está en el w3u, y cada import nuevo tiene archivo.
python3 -I - $A/war3map.w3u $N/war3map.j $A/rec/razas.json <<'EOF' || exit 1
import json, re, sys
w = open(sys.argv[1], 'rb').read()
j = open(sys.argv[2], encoding='latin-1').read()
ids = set(re.findall(r"'(z[vw][0-9A-C][0-9])'", j))
ids -= {'zv00', 'zw00'}  # bases de las fórmulas 'zv00' + Raza_Off(r) + k
falta = sorted(i for i in ids if w.count(i.encode()) == 0)
assert not falta, falta
d = json.load(open(sys.argv[3]))
for r, v in d['razas'].items():
    for rid in v['cambiadas']:
        assert w.count(rid.encode()) >= 1, rid
print('w3u: ids del j presentes', len(ids), '; filas nuevas', len(d['filas_nuevas']), '; imports nuevos', len(d['imports_nuevos']))
EOF
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

# ---- armar ----
# Archivos que cambian o se añaden: w3u, imp, iconos de barra, modelos y brasileños.
U=unidades-v32v; Bz=$U/brasil
{
  printf 'war3map.w3u\t%s\n' $A/war3map.w3u
  printf 'war3map.imp\t%s\n' $A/war3map.imp
  for f in $A/rec/JefeIconoRaza*.mdx; do printf 'UI\\HealthBarsHorizontal\\%s\t%s\n' "$(basename $f)" "$f"; done
  printf 'war3mapImported\\ShodoPan.mdx\t%s\n' "$PWD/$U/ShodoPan.mdx"
  printf 'war3mapImported\\Hydra Silver.mdx\t%s\n' "$PWD/$U/Hydra Silver.mdx"
  printf 'war3mapImported\\Furbolg Bone Elder.mdx\t%s\n' "$PWD/$U/Furbolg Bone Elder.mdx"
  printf 'ShodoPan.BLP\t%s\n' "$PWD/$U/ShodoPan.BLP"
  printf 'Hydra Silver.blp\t%s\n' "$PWD/$U/Hydra Silver.blp"
  printf 'war3mapImported\\Fetish.mdx\t%s\n' "$PWD/$Bz/Fetish.mdx"
  printf 'Fetish.blp\t%s\n' "$PWD/$Bz/Fetish.blp"
  printf 'war3mapImported\\FetishNegro.mdx\t%s\n' "$PWD/$Bz/FetishNegro.mdx"
  printf 'FetishNegro.blp\t%s\n' "$PWD/$Bz/FetishNegro.blp"
  printf 'war3mapImported\\TrollShaman.mdx\t%s\n' "$PWD/$Bz/TrollShaman.mdx"
  printf 'Textures\\TrollShaman.blp\t%s\n' "$PWD/$Bz/TrollShaman.blp"
  printf 'ReplaceableTextures\\CommandButtons\\BTNFetish.blp\t%s\n' "$PWD/$Bz/BTNFetish.blp"
  printf 'ReplaceableTextures\\CommandButtonsDisabled\\DISBTNFetish.blp\t%s\n' "$PWD/$Bz/DISBTNFetish.blp"
  for k in 1 2 3 4; do printf 'war3mapImported\\BraVoz%s.mp3\t%s\n' $k "$PWD/$Bz/BraVoz$k.mp3"; done
} > $P/cambios.tsv
python3 -I - $P/cambios.tsv $A/rec/razas.json <<'EOF' || exit 1
import json, sys
cam = {l.split('\t')[0].lower() for l in open(sys.argv[1]).read().splitlines()}
nuevos = {p.lower() for p in json.load(open(sys.argv[2]))['imports_nuevos']}
assert nuevos <= cam, sorted(nuevos - cam)
print('cambios', len(cam), 'de ellos nuevos en el imp', len(nuevos))
EOF
python3 -I -c "
import json;print('\n'.join(json.load(open('$A/rec/razas.json'))['imports_nuevos']))" > $P/nuevos.txt
for V in $N $N-lan; do
  B=TerrainDev-Titulo-${V/v32v/v32u}.w3x; O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  rm -rf -- $P/xb; $W mpq extract-all $B -o $P/xb > /dev/null || exit 1
  python3 -I - $P/xb $P/cambios.tsv "$PWD/$V/war3map.j" $P/$V.wts $P $P/nuevos.txt <<'EOF' || exit 1
import sys
from pathlib import Path
x, cam, J, WTS, P, NU = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5]), Path(sys.argv[6])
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
esperados = {l.lower() for l in NU.read_text().splitlines()}
assert {k.lower() for k in nuevos} == esperados, sorted({k.lower() for k in nuevos} ^ esperados)[:8]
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
cam={l.split('\t')[0].lower() for l in open('$P/cambios.tsv').read().splitlines()}|{'war3map.wts','war3map.j'}
nuevo={l.strip().lower() for l in open('$P/nuevos.txt')}
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif==cam-nuevo,(sorted(dif^(cam-nuevo))[:10])
assert not [n for n in d['OnlyInA'] if n.lower()!='(attributes)'],d['OnlyInA'][:5]
assert {n.lower() for n in d['OnlyInB']}==nuevo,(sorted({n.lower() for n in d['OnlyInB']}^nuevo)[:10])
print('$V frente a v32u: cambian',len(dif),'nuevos',len(nuevo))" || exit 1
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
