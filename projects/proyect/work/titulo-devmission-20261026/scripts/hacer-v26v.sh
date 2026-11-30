#!/bin/bash
# v26v (28/11/2026), sobre v26u: texturas de decorado a la mitad y TGA a BLP (texturas_v26v.py, blp_jpeg.py); el j sólo
# renombra los registros (v26v.py). Las texturas se montan una vez sobre v26u y cada variante pone su j.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26v-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
b26e7296b945863733cfab4ea93d0167b2d2fd01c06982c532a2b712b6b70842  TerrainDev-Titulo-v26u.w3x
SUMS
for v in -intro-original -prueba -lan -jugadores -jugadores-registro; do
  [ "$(head -c 512 TerrainDev-Titulo-v26u$v.w3x | sha256sum)" = "$(head -c 512 TerrainDev-Titulo-v26u.w3x | sha256sum)" ] || { echo "cabecera v26u$v"; exit 1; }
  $W mpq bytes-diff TerrainDev-Titulo-v26u.w3x TerrainDev-Titulo-v26u$v.w3x --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin);dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif<={'war3map.j'} and not d['OnlyInA'] and not d['OnlyInB'],dif" || { echo "v26u$v difiere en algo más que el j"; exit 1; }
done
# Texturas.
$W mpq extract-all TerrainDev-Titulo-v26u.w3x -o $P/x > /dev/null || exit 1
python3 -I scripts/texturas_v26v.py $P/x $P/t || exit 1
python3 -I scripts/texturas_v26v.py $P/x $P/t2 > /dev/null && diff -rq $P/t $P/t2 > /dev/null || { echo "texturas distintas en dos pasadas"; exit 1; }
mkdir -p v26v-texturas; cp $P/t/manifiesto.json v26v-texturas/
cp TerrainDev-Titulo-v26u.w3x $P/a.w3x
python3 -I -c "import json;m=json.load(open('$P/t/manifiesto.json'));print('\n'.join(m['quitar']))" > $P/quitar
python3 -I -c "import json;m=json.load(open('$P/t/manifiesto.json'));print('\n'.join(m['anadir']+m['reemplazar']))" > $P/poner
while read -r n; do
  $W mpq remove $P/a.w3x "$n" -o $P/b.w3x > /dev/null && mv $P/b.w3x $P/a.w3x || { echo "no se pudo quitar $n"; exit 1; }
done < $P/quitar
while read -r n; do
  $W mpq add $P/a.w3x "$n" --file "$P/t/${n//\\//}" -o $P/b.w3x > /dev/null && mv $P/b.w3x $P/a.w3x || { echo "no se pudo poner $n"; exit 1; }
done < $P/poner
echo "texturas montadas: $(wc -l < $P/quitar) quitadas, $(wc -l < $P/poner) puestas"
for v in "" -intro-original -prueba -lan -jugadores -jugadores-registro; do
  B=TerrainDev-Titulo-v26u$v.w3x; O=TerrainDev-Titulo-v26v$v.w3x; N=v26v$v; mkdir -p $N
  python3 -I scripts/v26v.py v26u$v/war3map.j $N/war3map.j || exit 1
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $P/a.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  # Cada archivo cambiado, tal cual salió de texturas_v26v.py.
  mkdir -p $P/re-t; while read -r n; do
    $W extract $O "$n" -o $P/re-t/f > /dev/null && cmp -s $P/re-t/f "$P/t/${n//\\//}" || { echo "$N: $n distinto al reextraer"; exit 1; }
  done < $P/poner
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin);m=json.load(open('$P/t/manifiesto.json'))
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)','war3map.j'}
assert dif==set(m['reemplazar']),sorted(dif^set(m['reemplazar']))
assert set(d['OnlyInA'])==set(m['quitar']) and set(d['OnlyInB'])==set(m['anadir']),(d['OnlyInA'],d['OnlyInB'])
print('cambios = manifiesto')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v26v-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v26v-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v26v-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v26v-lan/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26v v26v-intro-original v26v-prueba v26v-jugadores v26v-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
