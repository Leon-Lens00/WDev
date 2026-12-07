#!/bin/bash
# v29n (01/12/2026), sobre v29m: Shinigami ajustado (Q Cadena maldita con empalamiento y maldición, almas verdes de
# daño y azules de área hasta 5, W de 750, cadenas desde arriba, guadañas en la R, golpe final completo de la R,
# empalamientos a 0,65 de alto, escalas fijas). Objetos (objetos_v29n.py) y técnicas (v29n.py). Nombre con la versión.
#
# Sólo 2 mapas (normal y -prueba); cómo rehacer las demás variantes: cabecera de hacer-v29g.sh.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29n-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
PARES=${PARES:-"v29m v29n|v29m-prueba v29n-prueba"}
sha256sum -c --quiet <<SUMS || exit 1
044fefcf7572ee0f43ff7cc716af867c443335542e3d793434a668c01aa0db8d  TerrainDev-Titulo-v29m.w3x
f9a6db22c6cdb15b2eadbcea32d0507a5b618f712ac714998f750e2b6f7d3cc8  TerrainDev-Titulo-v29m-prueba.w3x
SUMS
for f in war3map.w3a war3map.w3b; do
  $W extract TerrainDev-Titulo-v29m.w3x "$f" -o $P/base/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v29m-prueba.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$f || { echo "prueba: $f distinto"; exit 1; }
done
B0=$P/base
python3 -I scripts/objetos_v29n.py $B0/war3map.w3a $B0/war3map.w3b $P/w3a $P/w3b || exit 1
python3 -I scripts/objetos_v29n.py $B0/war3map.w3a $B0/war3map.w3b $P/w3a2 $P/w3b2 > /dev/null || exit 1
for f in w3a w3b; do cmp -s $P/$f $P/${f}2 || { echo "$f distinto en dos pasadas"; exit 1; }; done
printf '%s\t%s\n' war3map.w3a $P/w3a war3map.w3b $P/w3b > $P/lista.tsv
IFS='|' read -ra LISTA <<< "$PARES"
for par in "${LISTA[@]}"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29n.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v29n.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W extract $B war3map.wts -o $P/$Bv.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/$Bv.wts $P/$N.wts $N || exit 1
  cp $P/lista.tsv $P/lista-$N.tsv; printf '%s\t%s\n' war3map.wts $P/$N.wts >> $P/lista-$N.tsv
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista-$N.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción distinta de $n"; exit 1; }
  done < $P/lista-$N.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.w3a','war3map.w3b','war3map.wts'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3a, w3b y wts')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
  WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
  cp $O $WOE/DevMission-$N.w3x && cmp $O $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
