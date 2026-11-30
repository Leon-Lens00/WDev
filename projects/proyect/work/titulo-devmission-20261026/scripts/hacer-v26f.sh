#!/bin/bash
# v26f (27/11/2026), sobre v26e: el terreno de The Caribbean v1.10.2 en el hueco suroeste de la malla (caribe_v26f.py)
# y el escenario 6, Costa del Caribe, con elfos de la noche (v26f.py). La -prueba entra directo ahí (prueba_v26f.py).
# Imports: un archivo de recursos con los 189 del Caribe, mezclado sobre cada mapa (mpq merge), cabecera HM3W conservada.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26f-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/base $P/m $P/dos
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
c8964d62e52a4e1651290ca6ad5b925d21b3bf0efa935be432045509d0ab6275  TerrainDev-Titulo-v26e.w3x
SUMS
(cd puntos/caribe-terreno && sha256sum -c --quiet SHA256SUMS && sha256sum -c --quiet imports.sha256) || exit 1
MIEM="war3map.w3e war3map.wpm war3map.shd war3map.doo war3map.w3d war3map.w3b war3map.imp"
# --- terreno y objetos: los mismos miembros en las tres bases; dos pasadas iguales ---
for m in $MIEM; do
  $W extract TerrainDev-Titulo-v26e.w3x $m -o $P/base/$m > /dev/null || exit 1
  for Bv in v26e-intro-original v26e-prueba; do
    $W extract TerrainDev-Titulo-$Bv.w3x $m -o $P/otro > /dev/null && cmp -s $P/base/$m $P/otro || { echo "$m distinto en $Bv"; exit 1; }
  done
done
cmp -s $P/base/war3map.w3e v26e/war3map.w3e || { echo "w3e de v26e distinto"; exit 1; }
python3 -I scripts/caribe_v26f.py $P/base puntos/caribe-terreno $P/m || exit 1
python3 -I scripts/caribe_v26f.py $P/base puntos/caribe-terreno $P/dos > /dev/null && diff -rq $P/m $P/dos || { echo "terreno distinto en dos pasadas"; exit 1; }
mkdir -p v26f; for m in $MIEM; do cp $P/m/$m v26f/$m; done
# --- archivo de recursos con los imports del Caribe ---
$W new $P/r0.w3x --tiles 16 > /dev/null || exit 1
i=0
while IFS=$'\t' read -r nombre rel; do
  $W mpq add $P/r$i.w3x "$nombre" --file "puntos/caribe-terreno/imports/$rel" -o $P/r$((i+1)).w3x > /dev/null || exit 1
  rm -f $P/r$i.w3x; i=$((i+1))
done < puntos/caribe-terreno/imports.tsv
$W mpq remove $P/r$i.w3x war3mapMap.tga -o $P/recursos.w3x > /dev/null || exit 1
$W mpq list $P/recursos.w3x 2>/dev/null | grep -ci '^war3map' | xargs -I{} echo "recursos: $i imports, {} miembros war3map* (de 'new')"
# --- los tres mapas ---
for par in "v26e v26f" "v26e-intro-original v26f-intro-original" "v26e-prueba v26f-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v26f.py $Bv/war3map.j $P/$N.j puntos-v26f.json > /dev/null || exit 1
  python3 -I scripts/v26f.py $Bv/war3map.j $P/dos.j puntos-v26f.json > /dev/null && cmp -s $P/dos.j $P/$N.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  case $N in
    *-prueba) python3 -I scripts/prueba_v26f.py $P/$N.j $N/war3map.j > /dev/null || exit 1 ;;
    *) cp $P/$N.j $N/war3map.j ;;
  esac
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
    $W extract $O "$nombre" -o $P/re > /dev/null && cmp -s $P/re "puntos/caribe-terreno/imports/$rel" || { echo "$N: import $nombre"; exit 1; }
  done < puntos/caribe-terreno/imports.tsv
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json puntos/caribe-terreno/imports.tsv war3map.j $MIEM <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
imports = {l.split('\t')[0].casefold() for l in open(sys.argv[2], encoding='utf-8') if l.strip()}
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == set(sys.argv[3:]), difieren
assert d['OnlyInA'] == [] and {n.casefold() for n in d['OnlyInB']} == imports, (d['OnlyInA'], len(d['OnlyInB']))
print('difieren', len(difieren), 'nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  echo "imports reextraídos iguales: $(wc -l < puntos/caribe-terreno/imports.tsv)"
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26f v26f-intro-original v26f-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
