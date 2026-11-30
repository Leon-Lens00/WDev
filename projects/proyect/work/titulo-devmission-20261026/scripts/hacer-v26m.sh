#!/bin/bash
# v26m (27/11/2026), sobre v26l: el terreno de la plantilla Zandalari (Classic 1.27b) en dos huecos de la malla
# (zandalari_v26m.py: selva al sureste, templo al noreste) y los escenarios 7 y 8 del Rush (v26m.py), orden
# 0 1 2 3 6 4 5 7 8; lore del templo en los tres juegos de diálogo (dialogo_v26m/guion_v26m.py + story.mjs en una copia
# del dialogue-system). La -prueba entra directo en la selva (registro lat/v26m-1.txt).
# Imports: un archivo de recursos con los 173 de Zandalari, mezclado sobre cada mapa (mpq merge), cabecera HM3W conservada.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26m-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/base $P/m $P/dos
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
befb61f9c05cea31ccf5058887f4074433a9ccd22bd5c114e648f47b7f48d276  TerrainDev-Titulo-v26l.w3x
445ab873fa49dc7b7e6379eff8b59cd2ad9bc06ae3b13dc45ac563b2e22e426a  TerrainDev-Titulo-v26l-intro-original.w3x
13cd9f60e1c587653e2326a6346d0b52b9f9fabd3e3afef3bf5f32d68afe6944  TerrainDev-Titulo-v26l-prueba.w3x
SUMS
Z=puntos/zandalari-terreno
(cd $Z && sha256sum -c --quiet SHA256SUMS && cd imports && sha256sum -c --quiet ../imports.sha256) || exit 1
[ "$(wc -l < $Z/imports.tsv)" = 173 ] || { echo "imports.tsv"; exit 1; }
# --- diálogo: tres juegos regenerados e iguales a los guardados ---
DS=/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/dialogue-system; DR=$P/dlgroot; DLG=scripts/dialogo_v26m
mkdir -p $DR/tools $DR/evidence $DR/src
cp $DS/tools/story.mjs $DR/tools/; cp $DS/evidence/portrait-registry.json $DR/evidence/; cp $DS/conversation.wc3dialogue.json $DR/orig.json
python3 -I $DLG/guion_v26m.py $DR > /dev/null || exit 1
for k in 1 2 3; do
  cmp -s $DR/v26m-$k.json $DLG/v26m-$k.json || { echo "guion $k distinto del guardado"; exit 1; }
  (cd $DR && node tools/story.mjs --input $DR/v26m-$k.json) | tail -1
  cmp -s $DR/src/DialogueData.j $DLG/DialogueData-$k.j || { echo "DialogueData $k distinto del guardado"; exit 1; }
  cmp -s $DR/src/DialogueProjection.j scripts/dialogo_v25x/DialogueProjection.j || { echo "proyección $k distinta de v25x"; exit 1; }
done
DJ="puntos-v26m.json $DLG scripts/dialogo_v26k/DialogueData.j scripts/dialogo_v25x/DialogueData.j"
# --- terreno y objetos: los mismos miembros en las tres bases; dos pasadas iguales ---
MIEM="war3map.w3e war3map.wpm war3map.shd war3map.doo war3map.w3d war3map.w3b war3map.imp"
for m in $MIEM; do
  $W extract TerrainDev-Titulo-v26l.w3x $m -o $P/base/$m > /dev/null || exit 1
  for Bv in v26l-intro-original v26l-prueba; do
    $W extract TerrainDev-Titulo-$Bv.w3x $m -o $P/otro > /dev/null && cmp -s $P/base/$m $P/otro || { echo "$m distinto en $Bv"; exit 1; }
  done
done
python3 -I scripts/zandalari_v26m.py $P/base $Z $P/m || exit 1
python3 -I scripts/zandalari_v26m.py $P/base $Z $P/dos > /dev/null && diff -rq $P/m $P/dos || { echo "terreno distinto en dos pasadas"; exit 1; }
python3 -I scripts/puntos_zandalari_v26m.py $P/m/war3map.wpm $P/m/zandalari.json $P/puntos.json > /dev/null || exit 1
cmp -s $P/puntos.json puntos-v26m.json || echo "aviso: puntos-v26m.json ya no son los provisionales calculados (puntos de Leon)"
mkdir -p v26m; for m in $MIEM; do cp $P/m/$m v26m/$m; done; cp $P/m/zandalari.json v26m/
# Miembros que cambian de verdad (la plantilla no tiene sombras: el shd queda igual que en v26l).
CAMB=$(for m in $MIEM; do cmp -s $P/m/$m $P/base/$m || echo $m; done)
echo "cambian:" $CAMB
# --- archivo de recursos con los imports de Zandalari ---
$W new $P/r0.w3x --tiles 16 > /dev/null || exit 1
i=0
while IFS=$'\t' read -r nombre rel; do
  $W mpq add $P/r$i.w3x "$nombre" --file "$Z/imports/$rel" -o $P/r$((i+1)).w3x > /dev/null || exit 1
  rm -f $P/r$i.w3x; i=$((i+1))
done < $Z/imports.tsv
$W mpq remove $P/r$i.w3x war3mapMap.tga -o $P/recursos.w3x > /dev/null || exit 1
$W mpq list $P/recursos.w3x 2>/dev/null | grep -ci '^war3map' | xargs -I{} echo "recursos: $i imports, {} miembros war3map* (de 'new')"
# --- los tres mapas ---
for par in "v26l v26m" "v26l-intro-original v26m-intro-original" "v26l-prueba v26m-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v26m.py $Bv/war3map.j $N/war3map.j $DJ > /dev/null || exit 1
  python3 -I scripts/v26m.py $Bv/war3map.j $P/dos.j $DJ > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  cp $B $P/c0.w3x
  for m in war3map.j $MIEM; do
    case $m in war3map.j) f=$N/war3map.j;; *) f=$P/m/$m;; esac
    $W mpq add $P/c0.w3x $m --file $f -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  done
  $W mpq merge $P/c0.w3x $P/recursos.w3x --prefer a -o $P/c1.w3x > /dev/null || exit 1
  { head -c 512 $B; tail -c +513 $P/c1.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  for m in war3map.j $MIEM; do
    case $m in war3map.j) f=$N/war3map.j;; *) f=$P/m/$m;; esac
    $W extract $O $m -o $P/re > /dev/null && cmp -s $P/re $f || { echo "$N: reextracción de $m distinta"; exit 1; }
  done
  while IFS=$'\t' read -r nombre rel; do
    $W extract $O "$nombre" -o $P/re > /dev/null && cmp -s $P/re "$Z/imports/$rel" || { echo "$N: import $nombre"; exit 1; }
  done < $Z/imports.tsv
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json $Z/imports.tsv war3map.j $CAMB <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
imports = {l.split('\t')[0].casefold() for l in open(sys.argv[2], encoding='utf-8') if l.strip()}
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == set(sys.argv[3:]), difieren
assert d['OnlyInA'] == [] and {n.casefold() for n in d['OnlyInB']} == imports, (d['OnlyInA'], len(d['OnlyInB']))
print('difieren', len(difieren), 'nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  echo "imports reextraídos iguales: $(wc -l < $Z/imports.tsv)"
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26m v26m-intro-original v26m-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
