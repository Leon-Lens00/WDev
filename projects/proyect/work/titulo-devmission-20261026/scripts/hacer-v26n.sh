#!/bin/bash
# v26n (27/11/2026), sobre v26m: aparición 15 % en el nPto más cercano / 85 % en cualquiera, runa de vida (+2) de la
# élite, Refuerzo del golem = +10 de vida, cajas verdes en las tandas 2/4/6/8, 100 zonas de munición, puntos de Leon
# en la selva y el templo (puntos_zandalari_v26n.py), dupla orcos + dinosaurios y elfos de sangre + dinosaurios
# (objetos_v26n.py, jefe_pres_v25r.py) y tercer juego de diálogo con ellos (dialogo_v26n). Ver v26n.py.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PY=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26n-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
970957015c00ef60c641a41e15d652c46e441cf09978de8b26403a12fc65fc29  TerrainDev-Titulo-v26m.w3x
65cf67e9dc990687f050e56dafd13ba1534b3a5b541ae158939739244235bb53  TerrainDev-Titulo-v26m-intro-original.w3x
cb962e5b537d57385cd017843448116bc891e1fd29ae0a8924fd1fbc4de2a0d1  TerrainDev-Titulo-v26m-prueba.w3x
SUMS
MOD=modelos/dinos-v26n
(cd $MOD && sha256sum -c --quiet SHA256SUMS) || { echo "modelos de dinosaurios cambiados"; exit 1; }
(cd puntos/guardado-zandalari-1408 && sha256sum -c --quiet SHA256SUMS) || { echo "guardado de Leon cambiado"; exit 1; }
# --- diálogo: tercer juego regenerado e igual al guardado ---
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v26n
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v26n.py $DR > /dev/null || exit 1
cmp -s $DR/v26n-3.json $DLG/v26n-3.json || { echo "guion distinto del guardado"; exit 1; }
(cd $DR && node tools/story.mjs --input $DR/v26n-3.json) | tail -1
cmp -s $DR/src/DialogueData.j $DLG/DialogueData-3.j || { echo "DialogueData 3 distinto del guardado"; exit 1; }
cmp -s $DR/src/DialogueProjection.j scripts/dialogo_v25x/DialogueProjection.j || { echo "proyección distinta de v25x"; exit 1; }
# --- puntos de Leon ---
python3 -I scripts/puntos_zandalari_v26n.py v26m/war3map.wpm v26m/zandalari.json puntos/guardado-zandalari-1408/puntos.json \
  puntos-v26m.json $P/puntos.json || exit 1
[ -f puntos-v26n.json ] && { cmp -s $P/puntos.json puntos-v26n.json || { echo "puntos-v26n.json distinto"; exit 1; }; } || cp $P/puntos.json puntos-v26n.json
# --- objetos y presentación de los jefes: dos pasadas iguales ---
OBJ="war3map.w3u war3map.imp UI\\HealthBarsHorizontal\\JefeIcono2.mdx UI\\HealthBarsHorizontal\\HealthJefe2.mdx"
for f in $OBJ; do
  n=${f##*\\}
  $W extract TerrainDev-Titulo-v26m.w3x "$f" -o $P/b0/$n > /dev/null || exit 1
  for Bv in v26m-intro-original v26m-prueba; do
    $W extract TerrainDev-Titulo-$Bv.w3x "$f" -o $P/b1/$n > /dev/null && cmp -s $P/b0/$n $P/b1/$n || { echo "$f distinto en $Bv"; exit 1; }
  done
done
for d in a b; do
  mkdir -p $P/$d
  python3 -I scripts/objetos_v26n.py $T/classic-assets/Units $MOD $P/b0/war3map.w3u $P/$d/war3map.w3u \
    $P/b0/war3map.imp $P/$d/war3map.imp $P/$d/rec > $P/$d/objetos.txt || exit 1
  $PY -I scripts/jefe_pres_v25r.py $P/$d/rec/jefes.json $MOD $P/$d/rec $P/b0 $P/$d/pres > $P/$d/medidas.txt || exit 1
  (cd $P/$d && sha256sum war3map.* rec/* pres/*.mdx pres/*.blp pres/medidas.json) > $P/$d.sum
done
cmp -s $P/a.sum $P/b.sum || { echo "objetos o presentación distintos en dos pasadas"; exit 1; }
head -1 $P/a/objetos.txt; cat $P/a/medidas.txt
mkdir -p v26n; cp $P/a/rec/jefes.json v26n/jefes-dinos-v26n.json; cp $P/a/rec/razas.json v26n/razas-dinos-v26n.json
cp $P/a/pres/medidas.json v26n/medidas-dinos-v26n.json
# --- lista de miembros: objetos, imports nuevos (modelos y texturas) y presentación reemplazada ---
: > $P/lista.tsv
for f in war3map.w3u war3map.imp; do printf '%s\t%s\n' $f $P/a/$f >> $P/lista.tsv; done
while IFS=$'\t' read -r n f; do printf '%s\t%s\n' "$n" "$MOD/$f" >> $P/lista.tsv; done < $P/a/rec/nuevos.tsv
while IFS=$'\t' read -r n f; do printf '%s\t%s\n' "$n" "$P/a/pres/$f" >> $P/lista.tsv; done < $P/a/rec/pres.tsv
[ $(wc -l < $P/a/rec/nuevos.tsv) = 24 ] && [ $(wc -l < $P/a/rec/pres.tsv) = 40 ] && [ $(wc -l < $P/lista.tsv) = 66 ] || { echo "lista incompleta"; exit 1; }
DJ="puntos-v26m.json puntos-v26n.json $P/a/rec/razas.json $P/a/pres/medidas.json scripts/dialogo_v26m $DLG scripts/dialogo_v25x/DialogueData.j"
for par in "v26m v26n" "v26m-intro-original v26n-intro-original" "v26m-prueba v26n-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v26n.py $Bv/war3map.j $N/war3map.j $DJ > /dev/null || exit 1
  DJb="puntos-v26m.json puntos-v26n.json $P/b/rec/razas.json $P/b/pres/medidas.json scripts/dialogo_v26m $DLG scripts/dialogo_v25x/DialogueData.j"
  python3 -I scripts/v26n.py $Bv/war3map.j $P/dos.j $DJb > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  $W mpq add $P/c0.w3x war3map.j --file $N/war3map.j -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción de $n distinta"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json $P/a/rec/nuevos.tsv $P/a/rec/pres.tsv <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
nuevos = {l.split('\t')[0].casefold() for l in open(sys.argv[2], encoding='utf-8') if l.strip()}
pres = {l.split('\t')[0].casefold() for l in open(sys.argv[3], encoding='utf-8') if l.strip()}
difieren = {x['Name'].casefold() for x in d['Differences']} - {'(attributes)', '(listfile)'}
assert difieren == pres | {'war3map.j', 'war3map.w3u', 'war3map.imp'}, sorted(difieren ^ (pres | {'war3map.j', 'war3map.w3u', 'war3map.imp'}))
assert d['OnlyInA'] == [] and {n.casefold() for n in d['OnlyInB']} == nuevos, (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), 'nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26n v26n-intro-original v26n-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
