#!/bin/bash
# v26a (27/11/2026), sobre v25z: zona militar de Toy Soldiers tras Village Protectors, con dos escenarios: el campo
# (no-muertos) y la base de Yetix (pingüinos, raza 8, nueva). Plan Proyect/docs/planes/devmission-zona-militar.md.
# Objetos y recursos: objetos_v26a.py (PenguinPack de Epsilon en modelos/pinguinos-v26a) y jefe_pres_v25r.py; terreno:
# toys_pegar.py con puntos/toys156-terreno; puntos: puntos_toys_v26a.py; diálogo: dialogo_v26a/guion_v26a.py +
# story.mjs en una copia (segundo juego de datos); j: v26a.py (+ prueba_v26a.py en la -prueba).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PY=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26a-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1 $P/a $P/b
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
a45e4a7ec689f6d8fa87379654bd1dbc12488696dd4b37e1ccda1e2b87899cd3  TerrainDev-Titulo-v25z.w3x
56be91946d162c6977785d3a1de8ac806090a39d87a229f42d109ab5f0ac5b34  TerrainDev-Titulo-v25z-intro-original.w3x
06d87a2e1b76ba28a25ad54b735d9de66d663741e5ca4169b9c0b25b8cfc78e9  TerrainDev-Titulo-v25z-prueba.w3x
SUMS
(cd modelos/pinguinos-v26a && sha256sum -c --quiet SHA256SUMS) || { echo "modelos de los pingüinos distintos"; exit 1; }
(cd puntos/toys156-terreno && sha256sum -c --quiet SHA256SUMS) || { echo "terreno de Toys distinto"; exit 1; }
# --- diálogo: guion -> segundo DialogueData con story.mjs en una copia (el original no se toca); igual al guardado ---
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v26a
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v26a.py $DR > /dev/null || exit 1
if [ -f $DLG/v26a.json ]; then
  cmp -s $DR/v26a.json $DLG/v26a.json || { echo "guion distinto del guardado"; exit 1; }
fi
(cd $DR && node tools/story.mjs --input $DR/v26a.json) | tail -1
if [ -f $DLG/DialogueData.j ]; then
  cmp -s $DR/src/DialogueData.j $DLG/DialogueData.j && cmp -s $DR/src/DialogueProjection.j $DLG/DialogueProjection.j || { echo "DialogueData distinto del guardado"; exit 1; }
else
  cp $DR/v26a.json $DR/src/DialogueData.j $DR/src/DialogueProjection.j $DLG/
fi
cmp -s $DLG/DialogueProjection.j scripts/dialogo_v25x/DialogueProjection.j || { echo "proyección distinta de v25x"; exit 1; }
# --- objetos, recursos, terreno y puntos (iguales en las tres bases y en dos pasadas) ---
TER="war3map.w3e war3map.wpm war3map.shd war3map.doo war3map.w3d"
OBJ="war3map.w3u war3map.w3b war3map.imp UI\\HealthBarsHorizontal\\JefeIcono2.mdx UI\\HealthBarsHorizontal\\HealthJefe2.mdx $TER"
for f in $OBJ; do
  n=${f##*\\}
  $W extract TerrainDev-Titulo-v25z.w3x "$f" -o $P/b0/$n > /dev/null || exit 1
  for Bv in v25z-intro-original v25z-prueba; do
    $W extract TerrainDev-Titulo-$Bv.w3x "$f" -o $P/b1/$n > /dev/null && cmp -s $P/b0/$n $P/b1/$n || { echo "$f distinto en $Bv"; exit 1; }
  done
done
for d in a b; do
  mkdir -p $P/$d/m
  python3 -I scripts/objetos_v26a.py $T/classic-assets/Units modelos/pinguinos-v26a $P/b0/war3map.w3u $P/$d/war3map.w3u \
    $P/b0/war3map.w3b $P/$d/m/war3map.w3b $P/b0/war3map.imp $P/$d/m/war3map.imp $P/$d/rec > $P/$d/objetos.txt || exit 1
  $PY -I scripts/jefe_pres_v25r.py $P/$d/rec/jefes.json modelos/pinguinos-v26a $P/$d/rec $P/b0 $P/$d/pres > $P/$d/medidas.txt || exit 1
  for f in $TER; do cp $P/b0/$f $P/$d/m/; done
  python3 -I scripts/toys_pegar.py $P/$d/m puntos/toys156-terreno $P/$d/ter > $P/$d/terreno.txt || exit 1
  $PY -I scripts/puntos_toys_v26a.py $P/$d/ter/war3map.wpm $P/$d/ter/war3map.doo $T/classic-assets/Units/DestructableData.slk \
    $P/$d/puntos.json $P/$d/puntos.png > $P/$d/puntos.txt || exit 1
  (cd $P/$d && sha256sum war3map.w3u rec/* pres/*.mdx pres/medidas.json ter/* puntos.json) > $P/$d.sum
done
cmp -s $P/a.sum $P/b.sum || { echo "los objetos, recursos, terreno o puntos no salen iguales dos veces"; exit 1; }
cat $P/a/objetos.txt $P/a/medidas.txt $P/a/terreno.txt $P/a/puntos.txt
mkdir -p v26a; cp $P/a/rec/jefes.json v26a/jefes-razas-v26a.json; cp $P/a/rec/razas.json v26a/razas-v26a.json
cp $P/a/pres/medidas.json v26a/medidas-razas-v26a.json; cp $P/a/puntos.json v26a/puntos-v26a.json; cp $P/a/puntos.png v26a/puntos-v26a.png
# --- lista de miembros: objetos, imports de la raza 8 (modelos/ de la carpeta de pingüinos), de Toys y terreno ---
: > $P/lista.tsv
printf '%s\t%s\n' war3map.w3u $P/a/war3map.w3u war3map.w3b $P/a/ter/war3map.w3b war3map.imp $P/a/ter/war3map.imp >> $P/lista.tsv
while IFS=$'\t' read -r n f; do
  case $f in modelos/*) f=modelos/pinguinos-v26a/${f#modelos/};; *) f=$P/a/$f;; esac
  [ -f "$f" ] || { echo "falta $f"; exit 1; }
  printf '%s\t%s\n' "$n" "$f" >> $P/lista.tsv
done < $P/a/rec/imports.tsv
while IFS=$'\t' read -r n f; do
  f=puntos/toys156-terreno/imp/$f; [ -f "$f" ] || { echo "falta $f"; exit 1; }
  printf '%s\t%s\n' "$n" "$f" >> $P/lista.tsv
done < $P/a/ter/imports.tsv
cut -f1 $P/lista.tsv | tail -n +4 | sort > $P/nuevos-esperados.txt
for f in $TER; do printf '%s\t%s\n' $f $P/a/ter/$f >> $P/lista.tsv; done
[ $(wc -l < $P/nuevos-esperados.txt) = 56 ] && [ $(wc -l < $P/lista.tsv) = 64 ] || { echo "lista incompleta"; wc -l $P/nuevos-esperados.txt $P/lista.tsv; exit 1; }
AJ="$P/a/pres/medidas.json $P/a/rec/razas.json $P/a/puntos.json $DLG/DialogueData.j scripts/dialogo_v25x/DialogueData.j"
BJ="$P/b/pres/medidas.json $P/b/rec/razas.json $P/b/puntos.json $DR/src/DialogueData.j scripts/dialogo_v25x/DialogueData.j"
for par in "v25z v26a" "v25z-intro-original v26a-intro-original" "v25z-prueba v26a-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  hacer_j() { python3 -I scripts/v26a.py $Bv/war3map.j $P/s.j $1 > /dev/null || return 1
    case $N in *-prueba) python3 -I scripts/prueba_v26a.py $P/s.j $2 > /dev/null ;; *) cp $P/s.j $2 ;; esac; }
  hacer_j "$AJ" $N/war3map.j || exit 1
  hacer_j "$BJ" $P/dos.j && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.w3u', 'war3map.w3b', 'war3map.imp',
    'war3map.w3e', 'war3map.wpm', 'war3map.doo', 'war3map.w3d'}, difieren  # shd: Toys y el hueco sin sombras
assert sorted(d['OnlyInB']) == esperados, set(d['OnlyInB']) ^ set(esperados)
assert d['OnlyInA'] == [], d['OnlyInA']
print('difieren', len(difieren), *difieren, '; nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26a v26a-intro-original v26a-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
