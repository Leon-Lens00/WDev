#!/bin/bash
# v27w (30/11/2026), sobre v27v: fuera todo lo de D.O.N (Leon: "vamos a remover todo lo relacionado con DON, modelos
# personajes y otros, si en un futuro lo volvemos a agregar tendremos este mapa o anteriores versiones de referencia").
# j: v27w.py (recortes en nuestras funciones y funciones/globales de D.O.N sin uso). Objetos e imports: objetos_v27w.py
# (por alcance, frente a D.O.N 2.1a y 1.8c originales, que sólo se leen). El archivo se crea de nuevo con mpq_crear.py
# (quitar 436 archivos con mpq remove serían ~50 min), se reconstruye con wc3ctl y lleva la cabecera HM3W de v27v.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v27w-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/q
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
D21=../battle-don-ref-20261112/descarga/BattlestadiumDON-2.1a.w3x
D18=../devmission-don18c-20261112/BattlestadiumDON-1.8c-original.w3x
sha256sum -c --quiet <<SUMS || exit 1
55dbefe53c8127fa2d3abf667d551cb6e0826bdce17b78e9328ab6c3db5236d1  TerrainDev-Titulo-v27v.w3x
2077c425d60f522be6f309127df04aa1f678c60cbfb45c20be5723ef923d0c43  TerrainDev-Titulo-v27v-intro-original.w3x
11ff75fb66b054467a26ba36b57ed5ca752df119b20925e3fcd8ee51b7b45760  TerrainDev-Titulo-v27v-prueba.w3x
3721cb8e0473f33f6bb16799ee28a22c62a1adae3ed9be568d5151c71b220708  TerrainDev-Titulo-v27v-lan.w3x
ade4a0932be7199af9ce80987087d6930da010283c0bf0714a50146ff16cd35c  TerrainDev-Titulo-v27v-jugadores.w3x
4b09f65ae14f9273b24db3604e3384bc7484843ec0f90f9d04c049a0ef9ecc4d  TerrainDev-Titulo-v27v-jugadores-registro.w3x
SUMS
# Las seis bases sólo difieren en el j.
for v in v27v-intro-original v27v-prueba v27v-lan v27v-jugadores v27v-jugadores-registro; do
  $W mpq bytes-diff TerrainDev-Titulo-v27v.w3x TerrainDev-Titulo-$v.w3x --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])" || { echo "$v: no sólo difiere el j"; exit 1; }
done
$W mpq extract-all TerrainDev-Titulo-v27v.w3x -o $P/x > /dev/null || exit 1
$W mpq extract-all $D21 -o $P/d21 > /dev/null || exit 1
$W mpq extract-all $D18 -o $P/d18 > /dev/null || exit 1
VAR="v27v:v27w v27v-intro-original:v27w-intro-original v27v-prueba:v27w-prueba v27v-lan:v27w-lan v27v-jugadores:v27w-jugadores v27v-jugadores-registro:v27w-jugadores-registro"
JS=""
for par in $VAR; do
  Bv=${par%%:*}; N=${par##*:}; mkdir -p $N
  $W extract TerrainDev-Titulo-$Bv.w3x war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27w.py $Bv/war3map.j $N/war3map.j $P/q/$N.q > $P/q/$N.log || { cat $P/q/$N.log; exit 1; }
  python3 -I scripts/v27w.py $Bv/war3map.j $P/dos.j $P/dos.q > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  echo "$N: $(tail -1 $P/q/$N.log)"
  JS="$JS $N/war3map.j"
done
cat $P/q/*.q > $P/quitado.txt
python3 -I scripts/objetos_v27w.py $P/x $P/quitado.txt $P/d21 $P/d18 $P/r $JS || exit 1
python3 -I scripts/objetos_v27w.py $P/x $P/quitado.txt $P/d21 $P/d18 $P/r2 $JS > /dev/null || exit 1
diff -rq $P/r $P/r2 > /dev/null || { echo "objetos distintos en dos pasadas"; exit 1; }
cp $P/r/manifiesto.json v27w-manifiesto.json
# Lista base: todo lo de v27v salvo lo quitado, el j y la contabilidad; los objetos e imp recortados.
python3 -I - $P <<'EOF' || exit 1
import json, sys
from pathlib import Path
P = Path(sys.argv[1]); x = P / 'x'
m = json.loads((P / 'r/manifiesto.json').read_text())
q = {n.lower() for n in m['quitar']}; rep = set(m['reemplazar'])
filas = []
for p in sorted(x.rglob('*')):
    if p.is_file():
        n = str(p.relative_to(x)).replace('/', '\\')
        if n in ('(attributes)', '(listfile)', 'war3map.j') or n.lower() in q:
            continue
        filas.append((n, str(P / 'r/archivos' / n.replace('\\', '/')) if n in rep else str(p)))
assert len(filas) + len(q) + 3 == sum(1 for p in x.rglob('*') if p.is_file()), 'cuenta'
assert all(n in {f[0] for f in filas} for n in rep)
(P / 'base.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
(P / 'listfile.txt').write_bytes(('\r\n'.join([f[0] for f in filas] + ['war3map.j']) + '\r\n').encode('latin-1'))
(P / 'quitar.txt').write_text(''.join(n + '\n' for n in m['quitar']), encoding='latin-1')
print('quedan', len(filas) + 1, 'quitados', len(q), 'reemplazados', len(rep))
EOF
for par in $VAR; do
  Bv=${par%%:*}; N=${par##*:}
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x
  { cat $P/base.tsv; printf 'war3map.j\t%s\n(listfile)\t%s\n' "$PWD/$N/war3map.j" "$P/listfile.txt"; } > $P/lista.tsv
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  [ "$(head -c 4 $P/c1.mpq)" = "MPQ$(printf '\x1a')" ] || { echo "$N: la reconstrucción no empieza por MPQ"; exit 1; }
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
m=json.load(open('$P/r/manifiesto.json'))
poner=set(m['reemplazar'])|{'war3map.j'}
quitar={n.lower() for n in m['quitar']}
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif==poner,(sorted(dif^poner)[:10])
falta={n.lower() for n in d['OnlyInA']}
assert falta==quitar and d['OnlyInB']==[],(sorted(falta^quitar)[:10],d['OnlyInB'])
print('frente a $Bv: cambian',len(dif),'y faltan',len(falta),'(todos los quitados)')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  ls -l $B $O | awk '{print $5, $9}'
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27w-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27w-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27w-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27w-lan/map.cfg
mkdir -p $P/jrx v27w-4j; $W mpq extract-all TerrainDev-Titulo-v27w-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27w-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27w-4j/map.cfg
[ "$(diff $P/4j.cfg v27w-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27w-4j/map.cfg
mkdir -p v27w-2j; sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27w-2j/map.cfg
[ "$(diff $P/4j.cfg v27w-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v27w-4jb; sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27w-4jb/map.cfg
[ "$(diff $P/4j.cfg v27w-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27w v27w-intro-original v27w-prueba v27w-jugadores v27w-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
