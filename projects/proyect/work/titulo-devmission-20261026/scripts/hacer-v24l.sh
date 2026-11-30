#!/bin/bash
# v24l (25/11/2026), sobre v24k: lo que vio Leon en v24k (docs/planes/devmission-v24l.md). j: v24l.py; objetos e
# imports: objetos_v24l.py; localizador de bolsas: efectos_v24l.py; sonidos del diálogo: sonidos_dialogo_v24l.py
# (guardados en sonidos/dialogo-v24l con SHA256SUMS). Cambian war3map.j, war3map.w3u y war3map.imp; 5 archivos nuevos.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v24l-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1 $P/a $P/b
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
e5da18e2332c9b60a8b02c1c7aef3d6d2e9089c6e8ab1a14fffe398de797d6b1  TerrainDev-Titulo-v24k.w3x
dedfcd61b8638956451500b09bc8c0d45e4d2cfcbcc2bea67594d91f424e2367  TerrainDev-Titulo-v24k-intro-original.w3x
SUMS
(cd sonidos/dialogo-v24l && sha256sum -c --quiet SHA256SUMS) || { echo "sonidos del diálogo distintos"; exit 1; }
# --- miembros de la base (iguales en las dos bases) ---
OBJ="war3map.w3u war3map.imp UI\\HealthBarsHorizontal\\TiendaIcono.mdx war3mapImported\\TiendaEsfera.mdx"
for f in $OBJ; do
  n=${f##*\\}
  $W extract TerrainDev-Titulo-v24k.w3x "$f" -o $P/b0/$n > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v24k-intro-original.w3x "$f" -o $P/b1/$n > /dev/null || exit 1
  cmp -s $P/b0/$n $P/b1/$n || { echo "$f distinto entre bases"; exit 1; }
done
for d in a b; do
  python3 -I scripts/efectos_v24l.py $P/b0/TiendaIcono.mdx $P/b0/TiendaEsfera.mdx texturas/jefe-esfera/Blue_Glow2.ppm $P/$d > $P/$d/efectos.txt || exit 1
  python3 -I scripts/objetos_v24l.py $P/b0/war3map.w3u $P/$d/war3map.w3u $P/b0/war3map.imp $P/$d/war3map.imp > $P/$d/objetos.txt || exit 1
  (cd $P/$d && sha256sum war3map.w3u war3map.imp BolsaIcono.mdx OroEsfera.mdx OroEsferaBrillo.blp) > $P/$d.sum
done
cmp -s $P/a.sum $P/b.sum || { echo "objetos o efectos distintos en dos pasadas"; exit 1; }
cat $P/a/efectos.txt $P/a/objetos.txt
# --- lista de miembros ---
cat > $P/lista.tsv <<LISTA
war3map.w3u	$P/a/war3map.w3u
war3map.imp	$P/a/war3map.imp
war3mapImported\\DialogoAbrir.wav	sonidos/dialogo-v24l/DialogoAbrir.wav
war3mapImported\\DialogoEscribir.wav	sonidos/dialogo-v24l/DialogoEscribir.wav
war3mapImported\\BolsaIcono.mdx	$P/a/BolsaIcono.mdx
war3mapImported\\OroEsfera.mdx	$P/a/OroEsfera.mdx
war3mapImported\\OroEsferaBrillo.blp	$P/a/OroEsferaBrillo.blp
LISTA
cut -f1 $P/lista.tsv | tail -n +3 | sort > $P/nuevos-esperados.txt
for par in "v24k v24l" "v24k-intro-original v24l-intro-original"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v24l.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v24l.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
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
assert set(difieren) - {'(attributes)', '(listfile)'} == {'war3map.j', 'war3map.w3u', 'war3map.imp'}, difieren
assert sorted(d['OnlyInB']) == esperados, set(d['OnlyInB']) ^ set(esperados)
assert d['OnlyInA'] == [], d['OnlyInA']
print('difieren', len(difieren), *difieren, '; nuevos', len(d['OnlyInB']))
PYEOF
  $W mpq verify $O | tail -1 | cut -c1-90
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v24l v24l-intro-original; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
