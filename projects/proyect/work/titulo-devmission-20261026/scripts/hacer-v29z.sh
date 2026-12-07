#!/bin/bash
# v29z (02/12/2026), sobre v29y: texturas de la interfaz (Leon: "apliquemos las fases para ver como quedan y su
# beneficio al peso"). interfaz_v29z.py quita 24 texturas sin uso y baja 5 al tamaño con que se ven; war3map.imp sin
# los quitados. j igual a v29y salvo el registro de la prueba (v29z.py); wts con la versión. Se crea de nuevo con
# mpq_crear.py y wc3ctl rebuild, como v27w, con la cabecera HM3W de v29y.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
P=/tmp/claude-1000/v29z-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
94976dd4705099ed3e0f30dc275d7b68738b607bd4d4d0c14b1c05f83271efff  TerrainDev-Titulo-v29y.w3x
87f61e3de55f03f1fe4b3135427b5ec9dd701c96bdc9a2392b5509c17efc4e15  TerrainDev-Titulo-v29y-prueba.w3x
SUMS
$W mpq bytes-diff TerrainDev-Titulo-v29y.w3x TerrainDev-Titulo-v29y-prueba.w3x --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif=={'war3map.j','war3map.wts'} and d['OnlyInA']==[] and d['OnlyInB']==[],(dif,d['OnlyInA'],d['OnlyInB'])" || { echo "las bases difieren en más que j y wts"; exit 1; }
$W mpq extract-all TerrainDev-Titulo-v29y.w3x -o $P/x > /dev/null || exit 1
python3 -I scripts/interfaz_v29z.py $P/x $P/r || exit 1
python3 -I scripts/interfaz_v29z.py $P/x $P/r2 > /dev/null || exit 1
diff -rq $P/r $P/r2 > /dev/null || { echo "interfaz distinta en dos pasadas"; exit 1; }
python3 -I - $P <<'PY' || exit 1
import json, sys
from pathlib import Path
P = Path(sys.argv[1]); x = P / 'x'
m = json.loads((P / 'r/manifiesto.json').read_text())
q = {n.lower() for n in m['quitar']}; rep = set(m['reemplazar'])
filas = []
for p in sorted(x.rglob('*')):
    if p.is_file():
        n = str(p.relative_to(x)).replace('/', '\\')
        if n in ('(attributes)', '(listfile)', 'war3map.j', 'war3map.wts') or n.lower() in q:
            continue
        filas.append((n, str(P / 'r/archivos' / n.replace('\\', '/')) if n in rep else str(p)))
assert len(filas) + len(q) + 4 == sum(1 for p in x.rglob('*') if p.is_file()), 'cuenta'
assert all(n in {f[0] for f in filas} for n in rep)
(P / 'base.tsv').write_text(''.join('%s\t%s\n' % f for f in filas), encoding='latin-1')
(P / 'listfile.txt').write_bytes(('\r\n'.join([f[0] for f in filas] + ['war3map.j', 'war3map.wts']) + '\r\n').encode('latin-1'))
print('quedan', len(filas) + 2, 'quitados', len(q), 'reemplazados', len(rep))
PY
for par in "v29y v29z" "v29y-prueba v29z-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v29z.py $Bv/war3map.j $N/war3map.j || exit 1
  python3 -I scripts/v29z.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W extract $B war3map.wts -o $P/$Bv.wts > /dev/null || exit 1
  python3 -I scripts/nombre_version.py $P/$Bv.wts $P/$N.wts $N || exit 1
  { cat $P/base.tsv; printf 'war3map.j\t%s\nwar3map.wts\t%s\n(listfile)\t%s\n' "$PWD/$N/war3map.j" "$P/$N.wts" "$P/listfile.txt"; } > $P/lista.tsv
  python3 -I scripts/mpq_crear.py $P/lista.tsv $P/c0.mpq > /dev/null || exit 1
  $W mpq rebuild $P/c0.mpq -o $P/c1.mpq > /dev/null || exit 1
  [ "$(head -c 4 $P/c1.mpq)" = "MPQ$(printf '\x1a')" ] || { echo "$N: la reconstrucción no empieza por MPQ"; exit 1; }
  { head -c 512 $B; cat $P/c1.mpq; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  $W extract $O war3map.wts -o $P/re > /dev/null && cmp -s $P/re $P/$N.wts || { echo "$N: reextracción del wts distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    [ "$n" = "(listfile)" ] && continue
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción distinta de $n"; exit 1; }
  done < <(grep -F -f <(python3 -I -c "import json;[print(n) for n in json.load(open('$P/r/manifiesto.json'))['reemplazar']]") $P/lista.tsv)
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
m=json.load(open('$P/r/manifiesto.json'))
poner=set(m['reemplazar'])|{'war3map.wts'}|({'war3map.j'} if '$N'.endswith('prueba') else set())
quitar={n.lower() for n in m['quitar']}
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
assert dif==poner,(sorted(dif^poner)[:10])
falta={n.lower() for n in d['OnlyInA']}
assert falta==quitar and d['OnlyInB']==[],(sorted(falta^quitar)[:10],d['OnlyInB'])
print('frente a $Bv: cambian',len(dif),'y faltan',len(falta),'(todos los quitados)')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  ls -l $B $O | awk '{print $5, $9}'
  sha256sum $O
  WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
  cp $O $WOE/DevMission-$N.w3x && cmp $O $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
rm -rf -- $P
echo salida 0
