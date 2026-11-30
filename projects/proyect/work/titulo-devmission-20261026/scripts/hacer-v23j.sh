#!/bin/bash
# v23j (24/11/2026): waves por raza sobre v23i (Gold Port). Una raza por partida: humanos, elfos de la noche,
# no-muertos, orcos o elfos sanguinarios; por ronda común, élite y jefe gigante de esa raza, con presentación, barra con
# icono y nombre. Objetos: objetos_v23j.py; recursos del jefe: jefe_pres_v23j.py; j: v23j.py.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PY=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v23j-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1 $P/a $P/b
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
(cd modelos/razas-v23j && sha256sum -c --quiet SHA256SUMS) || { echo "modelos de las razas distintos"; exit 1; }
# --- objetos y recursos de la base (iguales en v23i y v23i-prueba) ---
OBJ="war3map.w3u war3map.w3b war3map.imp UI\\HealthBarsHorizontal\\JefeIcono2.mdx UI\\HealthBarsHorizontal\\HealthJefe2.mdx"
for f in $OBJ; do
  n=${f##*\\}
  $W extract TerrainDev-Titulo-v23i.w3x "$f" -o $P/b0/$n > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v23i-prueba.w3x "$f" -o $P/b1/$n > /dev/null || exit 1
  cmp -s $P/b0/$n $P/b1/$n || { echo "$f distinto entre bases"; exit 1; }
done
for d in a b; do
  python3 -I scripts/objetos_v23j.py $T/classic-assets/Units modelos/razas-v23j $P/b0/war3map.w3u $P/$d/war3map.w3u \
    $P/b0/war3map.w3b $P/$d/war3map.w3b $P/b0/war3map.imp $P/$d/war3map.imp $P/$d/rec > $P/$d/objetos.txt || exit 1
  $PY -I scripts/jefe_pres_v23j.py $P/$d/rec/razas.json modelos/razas-v23j $P/$d/rec $P/b0 $P/$d/pres > $P/$d/medidas.txt || exit 1
  (cd $P/$d && sha256sum war3map.* rec/* pres/*.mdx pres/*.blp pres/medidas.json) > $P/$d.sum
done
cmp -s $P/a.sum $P/b.sum || { echo "los objetos o recursos no salen iguales dos veces"; exit 1; }
[ $(wc -l < $P/a.sum) = 192 ] || { echo "faltan objetos o recursos: $(wc -l < $P/a.sum)"; exit 1; }
cat $P/a/objetos.txt
mkdir -p v23j; cp $P/a/rec/razas.json v23j/razas-v23j.json; cp $P/a/pres/medidas.json v23j/medidas-jefes-v23j.json
# --- lista de miembros ---
: > $P/lista.tsv
for f in war3map.w3u war3map.w3b war3map.imp; do printf '%s\t%s\n' $f $P/a/$f >> $P/lista.tsv; done
while IFS=$'\t' read -r n f; do
  case $f in pres/*) printf '%s\t%s\n' "$n" "$P/a/$f";; *) printf '%s\t%s\n' "$n" "$P/a/rec/$f";; esac >> $P/lista.tsv
done < $P/a/rec/imports.tsv
[ $(wc -l < $P/lista.tsv) = 189 ] || { echo "lista incompleta"; exit 1; }
cut -f1 $P/lista.tsv | tail -n +4 | sort > $P/nuevos-esperados.txt
for par in "v23i 2498f8294a14de89a190239d51aab98c38303f3db010107989bf6045e71b9846 v23j normal" \
           "v23i-prueba 74e663f6c4c0d4a89c8059d3cb57b91da186b072d0fece06c1aa994e47231a69 v23j-prueba prueba"; do
  set -- $par; v=$1; H=$2; N=$3; m=$4
  B=TerrainDev-Titulo-$v.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/base.j > /dev/null || exit 1
  cmp -s $P/base.j $v/war3map.j || { echo "la base no coincide con $v/war3map.j"; exit 1; }
  [ $m = normal ] && a= || a=$m
  python3 -I scripts/v23j.py $v/war3map.j $N/war3map.j $P/a/rec/razas.json $P/a/pres/medidas.json $a || exit 1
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
  # bytes-diff en texto abrevia las listas largas ("..."): se lee el JSON.
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json $P/nuevos-esperados.txt <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
esperados = sorted(open(sys.argv[2]).read().split('\n')[:-1])
difieren = sorted(x['Name'] for x in d['Differences'])
assert set(difieren) <= {'(attributes)', '(listfile)', 'war3map.j', 'war3map.w3u', 'war3map.w3b', 'war3map.imp'}, difieren
assert sorted(d['OnlyInB']) == esperados, set(d['OnlyInB']) ^ set(esperados)
assert d['OnlyInA'] == [], d['OnlyInA']
print('difieren', len(difieren), *difieren, '; nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v23j v23j-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
