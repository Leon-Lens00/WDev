#!/bin/bash
# v24j (25/11/2026), sobre v24i: lore de Slendytubbies: The Devil Among Us, diálogo de llegada por escenario y una raza
# fija por escenario (Swamped nagas, la Ciudadela peruanos, Gold Port humanos). Objetos y recursos de las razas 5 y 6:
# objetos_v24j.py y jefe_pres_v24j.py; diálogo: dialogo_v24j (guion_v24j.py + tools/story.mjs); j: v24j.py.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PY=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v24j-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1 $P/a $P/b
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
c9c1f29ff753620a8ae13892b36bd1b300ed30e659371f0c4a7864f7e63972b6  TerrainDev-Titulo-v24i.w3x
48d801f31dd2fe057bd9886802f735c88e032e23563330ea9bd40efc3f2b85ca  TerrainDev-Titulo-v24i-intro-original.w3x
SUMS
(cd modelos/razas-v24j && sha256sum -c --quiet SHA256SUMS) || { echo "modelos de las razas distintos"; exit 1; }
# --- objetos y recursos de la base (iguales en las dos bases) ---
OBJ="war3map.w3u war3map.w3b war3map.imp UI\\HealthBarsHorizontal\\JefeIcono2.mdx UI\\HealthBarsHorizontal\\HealthJefe2.mdx"
for f in $OBJ; do
  n=${f##*\\}
  $W extract TerrainDev-Titulo-v24i.w3x "$f" -o $P/b0/$n > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v24i-intro-original.w3x "$f" -o $P/b1/$n > /dev/null || exit 1
  cmp -s $P/b0/$n $P/b1/$n || { echo "$f distinto entre bases"; exit 1; }
done
for d in a b; do
  python3 -I scripts/objetos_v24j.py $T/classic-assets/Units modelos/razas-v24j $P/b0/war3map.w3u $P/$d/war3map.w3u \
    $P/b0/war3map.w3b $P/$d/war3map.w3b $P/b0/war3map.imp $P/$d/war3map.imp $P/$d/rec > $P/$d/objetos.txt || exit 1
  $PY -I scripts/jefe_pres_v24j.py $P/$d/rec/jefes.json modelos/razas-v24j $P/$d/rec $P/b0 $P/$d/pres > $P/$d/medidas.txt || exit 1
  (cd $P/$d && sha256sum war3map.* rec/* pres/*.mdx pres/*.blp pres/medidas.json) > $P/$d.sum
done
cmp -s $P/a.sum $P/b.sum || { echo "los objetos o recursos no salen iguales dos veces"; exit 1; }
[ $(wc -l < $P/a.sum) = 51 ] || { echo "faltan objetos o recursos: $(wc -l < $P/a.sum)"; exit 1; }
cat $P/a/objetos.txt $P/a/medidas.txt
mkdir -p v24j; cp $P/a/rec/jefes.json v24j/jefes-razas-v24j.json; cp $P/a/rec/razas.json v24j/razas-v24j.json; cp $P/a/pres/medidas.json v24j/medidas-razas-v24j.json
# --- diálogo: guion -> DialogueData con story.mjs en una copia (el original no se toca); igual al guardado ---
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v24j
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v24j.py $DR > /dev/null && cmp -s $DR/v24j.json $DLG/v24j.json || { echo "guion distinto del guardado"; exit 1; }
(cd $DR && node tools/story.mjs --input $DR/v24j.json) | tail -1
cmp -s $DR/src/DialogueData.j $DLG/DialogueData.j && cmp -s $DR/src/DialogueProjection.j $DLG/DialogueProjection.j || { echo "DialogueData distinto del guardado"; exit 1; }
# --- lista de miembros ---
: > $P/lista.tsv
for f in war3map.w3u war3map.w3b war3map.imp; do printf '%s\t%s\n' $f $P/a/$f >> $P/lista.tsv; done
while IFS=$'\t' read -r n f; do printf '%s\t%s\n' "$n" "$P/a/$f" >> $P/lista.tsv; done < $P/a/rec/imports.tsv
[ $(wc -l < $P/lista.tsv) = 47 ] || { echo "lista incompleta"; exit 1; }
cut -f1 $P/lista.tsv | tail -n +4 | sort > $P/nuevos-esperados.txt
for par in "v24i v24j" "v24i-intro-original v24j-intro-original"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v24j.py $Bv/war3map.j $N/war3map.j $P/a/pres/medidas.json $P/a/rec/razas.json $DLG/DialogueData.j $DLG/DialogueProjection.j || exit 1
  python3 -I scripts/v24j.py $Bv/war3map.j $P/dos.j $P/b/pres/medidas.json $P/b/rec/razas.json $DLG/DialogueData.j $DLG/DialogueProjection.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción distinta de $n"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json $P/nuevos-esperados.txt <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
esperados = sorted(open(sys.argv[2]).read().split('\n')[:-1])
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.w3u', 'war3map.w3b', 'war3map.imp'}, difieren
assert sorted(d['OnlyInB']) == esperados, set(d['OnlyInB']) ^ set(esperados)
assert d['OnlyInA'] == [], d['OnlyInA']
print('difieren', len(difieren), *difieren, '; nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v24j v24j-intro-original; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
