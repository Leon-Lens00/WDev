#!/bin/bash
# v25s (26/11/2026), sobre v25r: Village Protectors como cuarto escenario en tres tramos, con el Pozo del Sol y su
# diálogo (plan Proyect/docs/planes/devmission-village-protectors.md). Terreno: vp_pegar_sur.py (VP al sur, sobre el
# terreno de v25q) y vp_leon_v25s.py (guardado de Leon, cliffs naturales); tramos: vp_tramos_v25s.py; pozo:
# efectos_v25s.py y objetos_v25s.py; diálogo: dialogo_v25s (guion_v25s.py + tools/story.mjs); j: v25s.py (+ prueba_v25s.py).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v25s-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1 $P/q0 $P/a $P/b
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
8d76966d14c0337690a1d4c76db0515e180f778cde6833dae6ad17b8520bff23  TerrainDev-Titulo-v25r.w3x
6fc7f89142e1a1935f13b66302f2534e61183c62e4d5d9cc163f5140f1d1805c  TerrainDev-Titulo-v25r-intro-original.w3x
7fc93a42be9ba9353159996cbf9bc43c6ca0a3e128630df7d0c2bde7d3184248  TerrainDev-Titulo-v25r-prueba.w3x
5321c28f14282acff2ed52c762c3ba4fbd9fcbaa6138f7f5ec50ae81de3ae746  TerrainDev-Titulo-v25q.w3x
SUMS
(cd modelos/pozo-v25s && sha256sum -c --quiet SHA256SUMS) || { echo "modelo del pozo distinto"; exit 1; }
(cd puntos/vp154-terreno && sha256sum -c --quiet SHA256SUMS) || { echo "terreno de VP distinto"; exit 1; }
(cd puntos/guardado-vp-1747 && sha256sum -c --quiet SHA256SUMS) || { echo "guardado de Leon distinto"; exit 1; }
# --- objetos de la base (iguales en las tres) y terreno de v25q (antes del pegado al este) ---
TER="war3map.w3e war3map.wpm war3map.shd war3map.doo war3map.w3i"
for f in war3map.w3u war3map.imp; do
  $W extract TerrainDev-Titulo-v25r.w3x $f -o $P/b0/$f > /dev/null || exit 1
  for Bv in v25r-intro-original v25r-prueba; do
    $W extract TerrainDev-Titulo-$Bv.w3x $f -o $P/b1/$f > /dev/null && cmp -s $P/b0/$f $P/b1/$f || { echo "$f distinto en $Bv"; exit 1; }
  done
done
for f in $TER; do
  $W extract TerrainDev-Titulo-v25q.w3x $f -o $P/q0/$f > /dev/null || exit 1
  for Bv in v25r v25r-intro-original v25r-prueba; do
    $W extract TerrainDev-Titulo-$Bv.w3x $f -o $P/b1/$f > /dev/null || exit 1
    [ $Bv = v25r ] && cp $P/b1/$f $P/b0/$f
    cmp -s $P/b0/$f $P/b1/$f || { echo "$f distinto en $Bv"; exit 1; }
  done
done
for d in a b; do
  python3 -I scripts/efectos_v25s.py modelos/pozo-v25s/PozoLife-VP154.mdx $P/$d/PozoSol.mdx > $P/$d/efectos.txt || exit 1
  python3 -I scripts/objetos_v25s.py $T/classic-assets/Units $P/b0/war3map.w3u $P/$d/war3map.w3u $P/b0/war3map.imp \
    $P/$d/war3map.imp PozoSol.mdx $P/$d/rec > $P/$d/objetos.txt || exit 1
  python3 -I scripts/vp_pegar_sur.py $P/q0 puntos/vp154-terreno $P/q0/war3map.w3i $P/$d/sur > $P/$d/sur.txt || exit 1
  python3 -I scripts/vp_leon_v25s.py $P/$d/sur puntos/guardado-vp-1747 $P/$d/ter > $P/$d/terreno.txt || exit 1
  python3 -I scripts/vp_tramos_v25s.py $P/$d/ter/war3map.wpm puntos/guardado-vp-1747/unidades.json $P/$d/tramos.json > $P/$d/tramos.txt || exit 1
  (cd $P/$d && sha256sum PozoSol.mdx war3map.* rec/* ter/* tramos.json) > $P/$d.sum
done
cmp -s $P/a.sum $P/b.sum || { echo "objetos, pozo, terreno o tramos no salen iguales dos veces"; exit 1; }
cat $P/a/efectos.txt $P/a/objetos.txt $P/a/terreno.txt $P/a/tramos.txt
mkdir -p v25s; cp $P/a/tramos.json v25s/tramos-v25s.json
# --- diálogo: guion -> DialogueData con story.mjs en una copia (el original no se toca); igual al guardado ---
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v25s
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v25s.py $DR > /dev/null || exit 1
if [ -f $DLG/v25s.json ]; then
  cmp -s $DR/v25s.json $DLG/v25s.json || { echo "guion distinto del guardado"; exit 1; }
fi
(cd $DR && node tools/story.mjs --input $DR/v25s.json) | tail -1
if [ -f $DLG/DialogueData.j ]; then
  cmp -s $DR/src/DialogueData.j $DLG/DialogueData.j && cmp -s $DR/src/DialogueProjection.j $DLG/DialogueProjection.j || { echo "DialogueData distinto del guardado"; exit 1; }
else
  cp $DR/v25s.json $DR/src/DialogueData.j $DR/src/DialogueProjection.j $DLG/
fi
# --- lista de miembros: objetos, el modelo del pozo y el terreno ---
printf '%s\t%s\n' war3map.w3u $P/a/war3map.w3u war3map.imp $P/a/war3map.imp > $P/lista.tsv
while IFS=$'\t' read -r n f; do printf '%s\t%s\n' "$n" "$P/a/$f" >> $P/lista.tsv; done < $P/a/rec/imports.tsv
cut -f1 $P/lista.tsv | tail -n +3 | sort > $P/nuevos-esperados.txt
for f in $TER; do printf '%s\t%s\n' $f $P/a/ter/$f >> $P/lista.tsv; done
[ $(wc -l < $P/nuevos-esperados.txt) = 1 ] && [ $(wc -l < $P/lista.tsv) = 8 ] || { echo "lista incompleta"; exit 1; }
for par in "v25r v25s" "v25r-intro-original v25s-intro-original" "v25r-prueba v25s-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  hacer_j() { python3 -I scripts/v25s.py $Bv/war3map.j $P/s.j $1/tramos.json $DLG/DialogueData.j $DLG/DialogueProjection.j scripts/dialogo_v24j/DialogueData.j > /dev/null || return 1
    case $N in *-prueba) python3 -I scripts/prueba_v25s.py $P/s.j $2 > /dev/null ;; *) cp $P/s.j $2 ;; esac; }
  hacer_j $P/a $N/war3map.j || exit 1
  hacer_j $P/b $P/dos.j && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.w3u', 'war3map.imp',
    'war3map.w3e', 'war3map.wpm', 'war3map.shd', 'war3map.doo', 'war3map.w3i'}, difieren
assert sorted(d['OnlyInB']) == esperados, set(d['OnlyInB']) ^ set(esperados)
assert d['OnlyInA'] == [], d['OnlyInA']
print('difieren', len(difieren), *difieren, '; nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v25s v25s-intro-original v25s-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
