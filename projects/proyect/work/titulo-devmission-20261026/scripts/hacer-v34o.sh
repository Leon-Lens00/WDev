#!/bin/bash
# v34o (08/12/2026), sobre v34n (y v34o-8 sobre v34n-8): poderes estilo Mega Man X, fase 1 y Tauren. T carga, A cargada
# (Firebolt Major de Vinz del color del jugador), G sección, Q W E R elige, F lanza (normal o cargado con la mejora).
# j: scripts/v34o.py + scripts/v34o_poderes.j; botones: scripts/objetos_v34o.py; Firebolt: scripts/firebolt_color_v34o.py
# (original de solo lectura en Proyect/descargas; Zap1_Red.blp del war3.mpq del juego). Uso: hacer-v34o.sh [armar]
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
G=/home/snz/Documentos/ChatGPT/FrozenThone/games/WarcraftIII-1.27b
FB="/home/snz/Documentos/ChatGPT/Proyect/descargas/warcraft3/misiles/vinz/biblioteca-originales/05-Magia-y-elementales/fire-missiles.313049/originales/Fire Missiles/Firebolt Major.mdx"
P=/tmp/claude-1000/s/070402625144/scratchpad/v34o-hacer
case $P in /tmp/claude-1000/s/070402625144/scratchpad/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
echo "3a3c0a317ceaa40e1190c3af4506af9a03a03907830863e30397e96b0e59d1e3  $FB" | sha256sum -c --quiet || exit 1
$W extract $G/war3.mpq 'Textures\Zap1_Red.blp' -o $P/Zap1_Red.blp > /dev/null || exit 1
N=v34o-modelos; mkdir -p $N
python3 -I scripts/firebolt_color_v34o.py "$FB" $P/Zap1_Red.blp $N 2> /dev/null > /dev/null || exit 1
python3 -I scripts/firebolt_color_v34o.py "$FB" $P/Zap1_Red.blp $P/m 2> /dev/null > /dev/null || exit 1
diff -rq $N $P/m > /dev/null || { echo "Firebolt: distinto en dos pasadas"; exit 1; }
for par in v34n:v34o:c7833e3324c6e19b7bd672da8b06334b5dcf537387d18376c04cf8d8055524c6 v34n-8:v34o-8:bd6044f791bbc576e0b4d23b851ae66a888c011a773e4c84491878724e92056b; do
  A=${par%%:*}; r=${par#*:}; V=${r%%:*}; H=${r#*:}
  B=TerrainDev-Titulo-$A.w3x; O=TerrainDev-Titulo-$V.w3x
  case $V in *-8) OPT=--prueba8;; *) OPT=;; esac
  echo "$H  $B" | sha256sum -c --quiet || exit 1
  $W extract $B war3map.j -o $P/in.j > /dev/null && cmp -s $P/in.j $A/war3map.j || { echo "$A: j distinto"; exit 1; }
  python3 -I scripts/v34o.py $A/war3map.j $P/a.j $OPT | sed "s/^/$V: /" || exit 1
  python3 -I scripts/v34o.py $A/war3map.j $P/b.j $OPT > /dev/null || exit 1
  cmp -s $P/a.j $P/b.j || { echo "$V: dos pasadas distintas"; exit 1; }
  mkdir -p $V; cp $P/a.j $V/war3map.j
  bash -c "$PJ $V/war3map.j" | tail -1 | grep -q 'Parse successful' && echo "$V: pJASS correcto" || { echo "$V: pJASS falla"; bash -c "$PJ $V/war3map.j" | tail -5; exit 1; }
  [ "$1" = armar ] || continue
  for x in wts w3a imp; do $W extract $B war3map.$x -o $P/in.$x > /dev/null || exit 1; done
  python3 -I scripts/objetos_v34o.py $P/in.w3a $P/$V.w3a $P/in.imp $P/$V.imp > /dev/null || exit 1
  python3 -I scripts/objetos_v34o.py $P/in.w3a $P/o2.w3a $P/in.imp $P/o2.imp > /dev/null || exit 1
  cmp -s $P/$V.w3a $P/o2.w3a && cmp -s $P/$V.imp $P/o2.imp || { echo "$V: objetos distintos en dos pasadas"; exit 1; }
  python3 -I scripts/nombre_version.py $P/in.wts $P/$V.wts $V || exit 1
  printf "war3map.j\t%s\nwar3map.wts\t%s\nwar3map.w3a\t%s\nwar3map.imp\t%s\n" "$V/war3map.j" "$P/$V.wts" "$P/$V.w3a" "$P/$V.imp" > $P/lista.tsv
  for j in 0 1 2 3 4 5 6 7; do printf "war3mapImported\\\\FireboltJ%s.mdx\t%s\n" $j "$N/FireboltJ$j.mdx" >> $P/lista.tsv; done
  printf "war3mapImported\\\\FireboltZapW.blp\t%s\n" "$N/FireboltZapW.blp" >> $P/lista.tsv
  cur=$B; k=0
  while IFS=$'\t' read -r r f; do
    k=$((k+1)); $W mpq add $cur "$r" --file "$f" -o $P/c$k.w3x > /dev/null || exit 1
    case $cur in $P/*) rm -f -- $cur;; esac; cur=$P/c$k.w3x
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $cur; } > $O; rm -f -- $cur
  while IFS=$'\t' read -r r f; do
    $W extract $O "$r" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "reextracción de $r distinta"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
dif={x['Name'].lower() for x in d['Differences']}-{'(attributes)','(listfile)'}
esp={'war3map.j','war3map.wts','war3map.w3a','war3map.imp'}
assert dif==esp,sorted(dif^esp)
nuevos=sorted((x if isinstance(x,str) else x.get('Name')).lower() for x in d['OnlyInB'])
esn=sorted(['war3mapimported\\\\fireboltj%d.mdx'%j for j in range(8)]+['war3mapimported\\\\fireboltzapw.blp'])
assert d['OnlyInA']==[] and nuevos==esn,(d['OnlyInA'],nuevos)
print('$V: cambian', len(dif), 'y entran', len(nuevos))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
rm -rf -- $P
echo salida 0
