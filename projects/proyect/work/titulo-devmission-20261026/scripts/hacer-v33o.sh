#!/bin/bash
# v33o (07/12/2026), sobre v33n: Misión Secreta (rescatar 10 supervivientes por mapa, sin indicador), sin misiones por
# wave ni maldiciones, sin muestras/cristales/runas de los enemigos, linterna infinita y jefes sin luz, sólo el
# Disparo básico (rifle) sin sobrecarga, sin técnicas de personajes. j: scripts/v33o.py; MisCuadro.mdx de un solo
# cuadro con el icono «?» del juego: scripts/cuadro_v33o.py. Cambian j, wts y war3mapImported\MisCuadro.mdx.
# Variantes: v33o, v33o-lan, v33o-mapa2 y v33o-tienda. Uso: hacer-v33o.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/home/snz/.claude/jobs/0868f83b/tmp/v33o-hacer
case $P in /home/snz/.claude/jobs/0868f83b/tmp/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
66a1fa7841216c5bbaa34c29f399f1e4d3931c5187d2b3266ba082fb9d318043  TerrainDev-Titulo-v33n.w3x
7f80950840e905bc7f86256b7c914f5d0b6e65470e3b04bb96415ede7c1505c2  TerrainDev-Titulo-v33n-lan.w3x
498daae9b4bdd4eb413b99ea1965eceb3108734f91183dce42623cb48b33104f  TerrainDev-Titulo-v33n-mapa2.w3x
0a81e10dac603780a023398f73fa59f9b05747718935c1bb0f61e0152df518b1  TerrainDev-Titulo-v33n-tienda.w3x
SUMS
base() { echo ${1/v33o/v33n}; }
VS="v33o v33o-lan v33o-mapa2 v33o-tienda"
for V in v33n v33n-lan v33n-mapa2 v33n-tienda; do
  $W extract TerrainDev-Titulo-$V.w3x war3map.j -o $P/$V.j > /dev/null && cmp -s $P/$V.j $V/war3map.j || { echo "$V: j distinto"; exit 1; }
done
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/cuadro_v33o.py $P/$d >> $P/$d.txt && node scripts/mdl_a_mdx.cjs $P/$d/MisCuadro.mdl $P/$d/MisCuadro.mdx >> $P/$d.txt || exit 1
  for V in $VS; do
    python3 -I scripts/v33o.py $(base $V)/war3map.j $P/$d/$V.j >> $P/$d.txt || exit 1
  done
done
diff -r $P/a $P/b > /dev/null && cmp -s $P/a.txt $P/b.txt || { echo "dos pasadas distintas"; exit 1; }
grep -q BTNSelectHeroOn $P/a/MisCuadro.mdx || { echo "MisCuadro sin el icono"; exit 1; }
cat $P/a.txt
for V in $VS; do
  mkdir -p $V; cp $P/a/$V.j $V/war3map.j; cp $P/a/MisCuadro.mdl $P/a/MisCuadro.mdx $V/
  $PJ $V/war3map.j | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; exit 1; }
done
[ "$1" = armar ] || { echo "preparado (sin armar los .w3x)"; rm -rf -- $P; exit 0; }

for V in $VS; do
  B=TerrainDev-Titulo-$(base $V).w3x
  O=TerrainDev-Titulo-$V.w3x
  $W extract $B war3map.wts -o $P/in.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  $W mpq add $B war3map.j --file $V/war3map.j -o $P/c1.w3x > /dev/null || exit 1
  $W mpq add $P/c1.w3x war3map.wts --file $P/$V.wts -o $P/c2.w3x > /dev/null || exit 1
  $W mpq add $P/c2.w3x 'war3mapImported\MisCuadro.mdx' --file $V/MisCuadro.mdx -o $P/c3.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c3.w3x; } > $O
  for par in "war3map.j $V/war3map.j" "war3map.wts $P/$V.wts" "war3mapImported\\MisCuadro.mdx $V/MisCuadro.mdx"; do
    set -- $par; $W extract $O "$1" -o $P/re > /dev/null && cmp -s $P/re $2 || { echo "$V: reextracción de $1 distinta"; exit 1; }
  done
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts','war3mapimported\\\\miscuadro.mdx'},dif
assert not [n for n in d['OnlyInA']+d['OnlyInB'] if n.lower()!='(attributes)'],(d['OnlyInA'],d['OnlyInB'])
print('$V: cambian j, wts y MisCuadro.mdx')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
rm -rf -- $P/lanx; mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v33o-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v33o-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v33o-lan/map.cfg || exit 1
rm -rf -- $P
echo salida 0
