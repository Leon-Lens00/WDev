#!/bin/bash
# v25d (26/11/2026), sobre v25c: recargas de personaje al 65 % (R al 50 %), premio del jefe (4 mejoras al azar con panel) y refuerzos lanzados.
# j: v25d.py (+ prueba_v25d.py en la -prueba); objetos: objetos_v25d.py (war3map.w3a).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v25d-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
1a302a8b223cce3bef66c88b827058c7e99dc4bace199bf2e03c4a9d174d7152  TerrainDev-Titulo-v25c.w3x
25448dca8e444c08511d15928c2e5ae8edc3a98338ad473a586a5b64907ef9f4  TerrainDev-Titulo-v25c-intro-original.w3x
6ea3ae812f674ee3d245539069d67881bf677fdb1543441fd247012543895c02  TerrainDev-Titulo-v25c-prueba.w3x
SUMS
# --- w3a: igual en las tres bases; se parchea dos veces y se compara ---
mkdir -p $P/b0 $P/b1 $P/b2 $P/a $P/b
$W extract TerrainDev-Titulo-v25c.w3x war3map.w3a -o $P/b0/war3map.w3a > /dev/null || exit 1
$W extract TerrainDev-Titulo-v25c-intro-original.w3x war3map.w3a -o $P/b1/war3map.w3a > /dev/null || exit 1
$W extract TerrainDev-Titulo-v25c-prueba.w3x war3map.w3a -o $P/b2/war3map.w3a > /dev/null || exit 1
cmp -s $P/b0/war3map.w3a $P/b1/war3map.w3a && cmp -s $P/b0/war3map.w3a $P/b2/war3map.w3a || { echo "w3a distinto entre bases"; exit 1; }
for d in a b; do python3 -I scripts/objetos_v25d.py $P/b0/war3map.w3a $P/$d/war3map.w3a > $P/$d/objetos.txt || exit 1; done
cmp -s $P/a/war3map.w3a $P/b/war3map.w3a || { echo "w3a distinto en dos pasadas"; exit 1; }
tail -1 $P/a/objetos.txt
printf 'war3map.w3a\t%s\n' $P/a/war3map.w3a > $P/lista.tsv
hacer_j() { python3 -I scripts/v25d.py $1 $P/s.j > /dev/null || return 1
  case $3 in *-prueba) python3 -I scripts/prueba_v25d.py $P/s.j $2 ;; *) cp $P/s.j $2 ;; esac; }
for par in "v25c v25d" "v25c-intro-original v25d-intro-original" "v25c-prueba v25d-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  E=$Bv/war3map.j
  hacer_j $E $N/war3map.j $N || exit 1
  hacer_j $E $P/dos.j $N > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
  python3 -I - $P/$N-diff.json <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.w3a'}, difieren
assert d['OnlyInB'] == [] and d['OnlyInA'] == [], (d['OnlyInA'], d['OnlyInB'])
print('difieren', len(difieren), *difieren)
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v25d v25d-intro-original v25d-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
