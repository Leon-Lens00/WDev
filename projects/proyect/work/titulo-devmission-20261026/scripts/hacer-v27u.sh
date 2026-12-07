#!/bin/bash
# v27u (30/11/2026), sobre v27t: menos peso. Recursos (recursos_v27u.py: duplicados fuera, presentación con Stand y
# Attack, texturas a calidad 90 y a la mitad las de mundo/efectos), música a 64 kbps nivelada por mediana
# (musica_v27u.py) y temas precargados por mapa (v27u.py). Seis variantes.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v27u-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
7e8cf3671becc7d8b492325e4e33ca8dd6d7af5adf6ed04a85c0f03007435c4c  TerrainDev-Titulo-v27t-intro-original.w3x
57300cdc59763bea3eff7eaedcee4245a747f2dbaf09a75c58858879d225a883  TerrainDev-Titulo-v27t-jugadores-registro.w3x
88ae114c62b38e37d9c0a251d129fecb5cdf1189cfdfef0a11b1571eed7893e3  TerrainDev-Titulo-v27t-jugadores.w3x
1c36e3f0b0a8e820f947e221956499fef0e68593bbb10884518b5904f6827426  TerrainDev-Titulo-v27t-lan.w3x
ae43d4a057662cde19f269d7ec03ed4053a1e1e5d579e52296d35954496d4c66  TerrainDev-Titulo-v27t-prueba.w3x
472182685d3284dfc2a1de69dad74eee02df27486a75e929b2e074f89875de00  TerrainDev-Titulo-v27t.w3x
SUMS
# Las seis bases sólo difieren en el j.
for v in v27t-intro-original v27t-prueba v27t-lan v27t-jugadores v27t-jugadores-registro; do
  $W mpq bytes-diff TerrainDev-Titulo-v27t.w3x TerrainDev-Titulo-$v.w3x --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])" || { echo "$v: no sólo difiere el j"; exit 1; }
done
$W mpq extract-all TerrainDev-Titulo-v27t.w3x -o $P/x > /dev/null || exit 1
python3 -I scripts/recursos_v27u.py $P/x $P/r || exit 1
python3 -I scripts/recursos_v27u.py $P/x $P/r2 > /dev/null || exit 1
diff -rq $P/r $P/r2 > /dev/null || { echo "recursos distintos en dos pasadas"; exit 1; }
python3 -I scripts/musica_v27u.py $P/x/war3mapImported $P/m > $P/musica.log || exit 1
python3 -I scripts/musica_v27u.py $P/x/war3mapImported $P/m2 > /dev/null || exit 1
diff -rq $P/m $P/m2 > /dev/null || { echo "música distinta en dos pasadas"; exit 1; }
cat $P/musica.log
# Lista de archivos a poner (nombre MPQ con \, archivo) y a quitar.
python3 -I - $P <<'EOF' || exit 1
import json, sys
from pathlib import Path
P = Path(sys.argv[1])
m = json.loads((P / 'r/manifiesto.json').read_text())
with open(P / 'poner.tsv', 'w') as f:
    for n in m['reemplazar']:
        f.write('%s\t%s\n' % (n, P / 'r/archivos' / n.replace('\\', '/')))
    for x in json.loads((P / 'm/musica.json').read_text()):
        f.write('war3mapImported\\%s\t%s\n' % (x['archivo'], P / 'm' / x['archivo']))
(P / 'quitar.txt').write_text(''.join(q + '\n' for q in m['quitar']))
print('poner', sum(1 for _ in open(P / 'poner.tsv')), 'quitar', len(m['quitar']))
EOF
# Base de recursos: primero se ponen, luego se quitan (cada remove reconstruye el archivo y lo compacta).
cp TerrainDev-Titulo-v27t.w3x $P/a.w3x
while IFS=$'\t' read -r n f; do
  $W mpq add $P/a.w3x "$n" --file "$f" -o $P/b.w3x > /dev/null && mv $P/b.w3x $P/a.w3x || { echo "no se pudo poner $n"; exit 1; }
done < $P/poner.tsv
while read -r n; do
  $W mpq remove $P/a.w3x "$n" -o $P/b.w3x > /dev/null && mv $P/b.w3x $P/a.w3x || { echo "no se pudo quitar $n"; exit 1; }
done < $P/quitar.txt
# Comprobar la base: cada archivo puesto, igual al reextraer; los quitados, ausentes.
mkdir -p $P/ax; $W mpq extract-all $P/a.w3x -o $P/ax > /dev/null || exit 1
while IFS=$'\t' read -r n f; do
  cmp -s "$P/ax/${n//\\//}" "$f" || { echo "base: $n distinto al reextraer"; exit 1; }
done < $P/poner.tsv
while read -r n; do
  [ ! -e "$P/ax/${n//\\//}" ] || { echo "base: sigue $n"; exit 1; }
done < $P/quitar.txt
for par in "v27t v27u" "v27t-intro-original v27u-intro-original" "v27t-prueba v27u-prueba" "v27t-lan v27u-lan" \
           "v27t-jugadores v27u-jugadores" "v27t-jugadores-registro v27u-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v27u.py $Bv/war3map.j $P/r/duplicados.json $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v27u.py $Bv/war3map.j $P/r/duplicados.json $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $P/a.w3x war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  $W mpq rebuild $P/c0.w3x -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W mpq bytes-diff $P/a.w3x $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('frente a la base: difiere el j')" || exit 1
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
poner={l.split('\t')[0] for l in open('$P/poner.tsv')}|{'war3map.j'}
quitar={l.strip() for l in open('$P/quitar.txt')}
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif==poner,(sorted(dif^poner)[:10])
assert set(d['OnlyInA'])<=quitar and d['OnlyInB']==[],(set(d['OnlyInA'])-quitar,d['OnlyInB'])
print('frente a $Bv: cambian',len(dif),'y faltan',len(d['OnlyInA']),'de',len(quitar),'quitados (los demás no estaban en el listfile)')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  ls -l $B $O | awk '{print $5, $9}'
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v27u-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27u-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v27u-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v27u-lan/map.cfg
mkdir -p $P/jrx v27u-4j; $W mpq extract-all TerrainDev-Titulo-v27u-jugadores-registro.w3x -o $P/jrx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v27u-jugadores-registro.w3x $P/jrx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $P/4j.cfg || exit 1
sed -E 's/^(map_slot[2467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27u-4j/map.cfg
[ "$(diff $P/4j.cfg v27u-4j/map.cfg | grep -c '^>')" = 4 ] || { echo "4j: no se cerraron 4 huecos"; exit 1; }
grep '^map_size\|^map_sha1' v27u-4j/map.cfg
mkdir -p v27u-2j
sed -E 's/^(map_slot[123467] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27u-2j/map.cfg
[ "$(diff $P/4j.cfg v27u-2j/map.cfg | grep -c '^>')" = 6 ] || { echo "2j: no se cerraron 6 huecos"; exit 1; }
mkdir -p v27u-4jb
sed -E 's/^(map_slot[2367] = 0 255) 0 /\1 1 /' $P/4j.cfg > v27u-4jb/map.cfg
[ "$(diff $P/4j.cfg v27u-4jb/map.cfg | grep -c '^>')" = 4 ] || { echo "4jb: no se cerraron 4 huecos"; exit 1; }
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v27u v27u-intro-original v27u-prueba v27u-jugadores v27u-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
