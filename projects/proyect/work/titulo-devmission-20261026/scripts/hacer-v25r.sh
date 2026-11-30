#!/bin/bash
# v25r (26/11/2026), sobre v25q: raza 7, demonios de Village Protectors, y el terreno de VP pegado al sureste
# (plan Proyect/docs/planes/devmission-village-protectors.md). Objetos y recursos: objetos_v25r.py y jefe_pres_v25r.py;
# terreno: vp_pegar.py con puntos/vp154-terreno (copia de VP_ENG_V154.w3x); j: v25r.py (+ prueba_v25r.py en la -prueba).
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PY=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v25r-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1 $P/a $P/b $P/t
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
5321c28f14282acff2ed52c762c3ba4fbd9fcbaa6138f7f5ec50ae81de3ae746  TerrainDev-Titulo-v25q.w3x
d966582155fd86a637ed44e2d390a5edb694aeb42015d0184f7a625b624fc046  TerrainDev-Titulo-v25q-intro-original.w3x
cc43234f4bf1ab23da8372d9a6e3b9e908c6a5984384508e8d31cdbdc1c82b00  TerrainDev-Titulo-v25q-prueba.w3x
SUMS
(cd modelos/razas-v25r && sha256sum -c --quiet SHA256SUMS) || { echo "modelos de la raza 7 distintos"; exit 1; }
(cd puntos/vp154-terreno && sha256sum -c --quiet SHA256SUMS) || { echo "terreno de VP distinto"; exit 1; }
# --- objetos, recursos y terreno de la base (iguales en las tres bases) ---
TER="war3map.w3e war3map.wpm war3map.shd war3map.doo war3map.w3i"
OBJ="war3map.w3u war3map.w3b war3map.imp UI\\HealthBarsHorizontal\\JefeIcono2.mdx UI\\HealthBarsHorizontal\\HealthJefe2.mdx $TER"
for f in $OBJ; do
  n=${f##*\\}
  $W extract TerrainDev-Titulo-v25q.w3x "$f" -o $P/b0/$n > /dev/null || exit 1
  for Bv in v25q-intro-original v25q-prueba; do
    $W extract TerrainDev-Titulo-$Bv.w3x "$f" -o $P/b1/$n > /dev/null && cmp -s $P/b0/$n $P/b1/$n || { echo "$f distinto en $Bv"; exit 1; }
  done
done
for d in a b; do
  python3 -I scripts/objetos_v25r.py $T/classic-assets/Units modelos/razas-v25r $P/b0/war3map.w3u $P/$d/war3map.w3u \
    $P/b0/war3map.w3b $P/$d/war3map.w3b $P/b0/war3map.imp $P/$d/war3map.imp $P/$d/rec > $P/$d/objetos.txt || exit 1
  $PY -I scripts/jefe_pres_v25r.py $P/$d/rec/jefes.json modelos/razas-v25r $P/$d/rec $P/b0 $P/$d/pres > $P/$d/medidas.txt || exit 1
  python3 -I scripts/vp_pegar.py $P/b0 puntos/vp154-terreno $P/b0/war3map.w3i $P/$d/ter > $P/$d/terreno.txt || exit 1
  (cd $P/$d && sha256sum war3map.* rec/* pres/*.mdx pres/medidas.json ter/*) > $P/$d.sum
done
cmp -s $P/a.sum $P/b.sum || { echo "los objetos, recursos o terreno no salen iguales dos veces"; exit 1; }
cat $P/a/objetos.txt $P/a/medidas.txt $P/a/terreno.txt
mkdir -p v25r; cp $P/a/rec/jefes.json v25r/jefes-razas-v25r.json; cp $P/a/rec/razas.json v25r/razas-v25r.json; cp $P/a/pres/medidas.json v25r/medidas-razas-v25r.json
# --- lista de miembros: objetos, imports nuevos (modelos/ de la carpeta de modelos) y terreno ---
: > $P/lista.tsv
for f in war3map.w3u war3map.w3b war3map.imp; do printf '%s\t%s\n' $f $P/a/$f >> $P/lista.tsv; done
while IFS=$'\t' read -r n f; do
  case $f in modelos/*) f=modelos/razas-v25r/${f#modelos/};; *) f=$P/a/$f;; esac
  [ -f "$f" ] || { echo "falta $f"; exit 1; }
  printf '%s\t%s\n' "$n" "$f" >> $P/lista.tsv
done < $P/a/rec/imports.tsv
cut -f1 $P/lista.tsv | tail -n +4 | sort > $P/nuevos-esperados.txt
for f in $TER; do printf '%s\t%s\n' $f $P/a/ter/$f >> $P/lista.tsv; done
[ $(wc -l < $P/nuevos-esperados.txt) = 48 ] && [ $(wc -l < $P/lista.tsv) = 56 ] || { echo "lista incompleta"; exit 1; }
for par in "v25q v25r" "v25q-intro-original v25r-intro-original" "v25q-prueba v25r-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  hacer_j() { python3 -I scripts/v25r.py $Bv/war3map.j $P/s.j $1/pres/medidas.json $1/rec/razas.json > /dev/null || return 1
    case $N in *-prueba) python3 -I scripts/prueba_v25r.py $P/s.j $2 > /dev/null ;; *) cp $P/s.j $2 ;; esac; }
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
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.w3u', 'war3map.w3b', 'war3map.imp',
    'war3map.w3e', 'war3map.wpm', 'war3map.shd', 'war3map.doo', 'war3map.w3i'}, difieren
assert sorted(d['OnlyInB']) == esperados, set(d['OnlyInB']) ^ set(esperados)
assert d['OnlyInA'] == [], d['OnlyInA']
print('difieren', len(difieren), *difieren, '; nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v25r v25r-intro-original v25r-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
