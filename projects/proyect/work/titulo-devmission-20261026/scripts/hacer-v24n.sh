#!/bin/bash
# v24n (25/11/2026), sobre v24m: tres escenarios seguidos, 3 oleadas por escenario, READY, Vampirismo, munición de
# élite (docs/planes/devmission-v24n.md). j: v24n.py (+ prueba_v24n.py para la variante -prueba); objetos e imports:
# objetos_v24n.py; modelo Ready: efectos_v24n.py sobre ModelEditor/exports/ready-nebula-v4.zip (sólo lectura); voz:
# sonido_ready_v24n.py (guardada en sonidos/ready-v24n con SHA256SUMS). Cambian war3map.j, war3map.w3u y war3map.imp;
# 13 archivos nuevos.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v24n-hacer
ZIP=/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/exports/ready-nebula-v4.zip
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P/b0 $P/b1 $P/a $P/b
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
56af2496c573460eed0b25772ed2a47f9e4d8a64cc586e1b743e963873a02e1d  TerrainDev-Titulo-v24m.w3x
8fd01938aa18bc7cb27ae09e5d05437559c4c85a6a20ab15f5e1a489ec0fe8c5  TerrainDev-Titulo-v24m-intro-original.w3x
SUMS
(cd sonidos/ready-v24n && sha256sum -c --quiet SHA256SUMS) || { echo "voz Ready distinta"; exit 1; }
sha256sum $ZIP
# --- miembros de la base (iguales en las dos bases) ---
for f in war3map.w3u war3map.imp; do
  $W extract TerrainDev-Titulo-v24m.w3x "$f" -o $P/b0/$f > /dev/null || exit 1
  $W extract TerrainDev-Titulo-v24m-intro-original.w3x "$f" -o $P/b1/$f > /dev/null || exit 1
  cmp -s $P/b0/$f $P/b1/$f || { echo "$f distinto entre bases"; exit 1; }
done
for d in a b; do
  python3 -I scripts/efectos_v24n.py $ZIP $P/$d > $P/$d/efectos.txt || exit 1
  python3 -I scripts/objetos_v24n.py $P/b0/war3map.w3u $P/$d/war3map.w3u $P/b0/war3map.imp $P/$d/war3map.imp > $P/$d/objetos.txt || exit 1
  (cd $P/$d && sha256sum war3map.w3u war3map.imp ReadyNebula.mdx ReadyNebulaV4/*.blp) > $P/$d.sum
done
cmp -s $P/a.sum $P/b.sum || { echo "objetos o efectos distintos en dos pasadas"; exit 1; }
cat $P/a/efectos.txt $P/a/objetos.txt
# --- lista de miembros ---
{
  printf 'war3map.w3u\t%s\n' $P/a/war3map.w3u
  printf 'war3map.imp\t%s\n' $P/a/war3map.imp
  printf 'war3mapImported\\ReadyNebula.mdx\t%s\n' $P/a/ReadyNebula.mdx
  printf 'war3mapImported\\Ready.wav\t%s\n' sonidos/ready-v24n/Ready.wav
  for b in BevelLight EdgeGlow Enamel FaceSheen Flash LocalLight RunePlate Scan Spark Steel Trace; do
    printf 'ReadyNebulaV4\\%s.blp\t%s\n' $b $P/a/ReadyNebulaV4/$b.blp
  done
} > $P/lista.tsv
cut -f1 $P/lista.tsv | tail -n +3 | sort > $P/nuevos-esperados.txt
[ $(wc -l < $P/nuevos-esperados.txt) = 13 ] || exit 1
for par in "v24m v24n -" "v24m-intro-original v24n-intro-original -" "v24m v24n-prueba prueba"; do
  set -- $par; Bv=$1; N=$2; X=$3
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v24n.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v24n.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  if [ $X = prueba ]; then
    python3 -I scripts/prueba_v24n.py $P/dos.j $N/war3map.j || exit 1
    python3 -I scripts/prueba_v24n.py $P/dos.j $P/tres.j > /dev/null && cmp -s $P/tres.j $N/war3map.j || { echo "$N: j de prueba distinto en dos pasadas"; exit 1; }
  fi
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
for N in v24n v24n-intro-original v24n-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
