#!/bin/bash
# v29y (02/12/2026), sobre v29x: maná de la R (100, recarga 20 s; 30 por mapa, 0,5/s y bajas) y los 83 modelos de la
# presentación de jefes otra vez sin recortar (el recorte de v27u los dejaba sin verse): se copian de v27t, iguales a los
# de v26u. Cambian j (v29y.py), w3u y w3a (objetos_v29y.py), wts y los modelos de pres_v29y.txt.
#
# Sólo 2 mapas (normal y -prueba); cómo rehacer las demás variantes: cabecera de hacer-v29g.sh.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29y-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/base
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
PARES=${PARES:-"v29x v29y|v29x-prueba v29y-prueba"}
sha256sum -c --quiet <<SUMS || exit 1
b1a69545513b6f2560a106016fb823bbd3d805bca44255e9d0325650352fc135  TerrainDev-Titulo-v29x.w3x
a20afc50b442ebca3bffe4d544c536e3b111d0a443ab942311690b0f39be497f  TerrainDev-Titulo-v29x-prueba.w3x
472182685d3284dfc2a1de69dad74eee02df27486a75e929b2e074f89875de00  TerrainDev-Titulo-v27t.w3x
SUMS
for f in war3map.w3a war3map.w3u; do
  $W extract TerrainDev-Titulo-v29x.w3x "$f" -o $P/base/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v29x-prueba.w3x "$f" -o $P/otro > /dev/null && cmp -s $P/otro $P/base/$f || { echo "prueba: $f distinto"; exit 1; }
done
B0=$P/base
python3 -I scripts/objetos_v29y.py $B0/war3map.w3u $B0/war3map.w3a $P/w3u $P/w3a > /dev/null || exit 1
python3 -I scripts/objetos_v29y.py $B0/war3map.w3u $B0/war3map.w3a $P/w3u2 $P/w3a2 > /dev/null && cmp -s $P/w3u $P/w3u2 && cmp -s $P/w3a $P/w3a2 || { echo "objetos distintos en dos pasadas"; exit 1; }
printf '%s\t%s\n' war3map.w3u $P/w3u war3map.w3a $P/w3a > $P/lista.tsv
# Modelos de la presentación sin recortar, de v27t; en v29x deben ser distintos (los recortados).
mkdir -p $P/pres
while IFS= read -r n; do
  b=$P/pres/$(basename "${n//\\//}")
  $W extract TerrainDev-Titulo-v27t.w3x "$n" -o "$b" > /dev/null || { echo "falta $n en v27t"; exit 1; }
  $W extract TerrainDev-Titulo-v29x.w3x "$n" -o $P/otro > /dev/null || { echo "falta $n en v29x"; exit 1; }
  cmp -s $P/otro "$b" && { echo "$n ya igual en v29x"; exit 1; }
  printf '%s\t%s\n' "$n" "$b" >> $P/lista.tsv
done < scripts/pres_v29y.txt
[ $(wc -l < $P/lista.tsv) -eq 85 ] || { echo "lista: $(wc -l < $P/lista.tsv)"; exit 1; }
IFS='|' read -ra LISTA <<< "$PARES"
for par in "${LISTA[@]}"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29y.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v29y.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
pres={l.strip() for l in open('scripts/pres_v29y.txt',encoding='latin-1') if l.strip()}
assert len(pres)==83
assert dif=={'war3map.j','war3map.w3u','war3map.w3a','war3map.wts'}|pres and d['OnlyInA']==[] and d['OnlyInB']==[],(dif^({'war3map.j','war3map.w3u','war3map.w3a','war3map.wts'}|pres),d['OnlyInA'],d['OnlyInB'])
print('difieren j, w3u, w3a, wts y', len(pres), 'modelos')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
  WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
  cp $O $WOE/DevMission-$N.w3x && cmp $O $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
