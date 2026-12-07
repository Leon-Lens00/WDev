#!/bin/bash
# v30h (03/12/2026): sobre v30g. Zombi Peruano (peruano_v30h.py: w3u, w3b, imp y 6 imports), décimas en cartas 151/153,
# rachas con grupos al azar y sonidos de KillZone/Dev Us (sonidos/v30h, 48 MP3), chat propio y luz en los dos jefes
# (v30h.py). También la variante -lan (lan_v30h.py: registro con -registro) y su map.cfg para ydhost.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
PYP=/home/snz/Documentos/ChatGPT/Proyect/work/shots-vol-i-origen-20261022/plot-env/bin/python
P=/tmp/claude-1000/v30h-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
B=TerrainDev-Titulo-v30g.w3x; N=v30h; mkdir -p $N $N-lan
echo "f1dd519ed87980d760c60f20a7e11f302ae22e80cb68f3da0f7a1cb91ed6670f  $B" | sha256sum -c --quiet || exit 1
(cd modelos/peruano-v30h && sha256sum -c --quiet SHA256SUMS) || { echo "modelos del zombi cambiados"; exit 1; }
(cd sonidos/v30h && sha256sum -c --quiet SHA256SUMS) || { echo "sonidos cambiados"; exit 1; }
$W mpq extract-all $B -o $P/x > /dev/null || exit 1
cmp -s $P/x/war3map.j v30g/war3map.j || { echo "la base no coincide con v30g/war3map.j"; exit 1; }
# Objetos e imports del zombi (dos pasadas iguales).
for k in 1 2; do
  mkdir -p $P/per$k/rec
  $PYP -I scripts/peruano_v30h.py $T/classic-assets/Units modelos/peruano-v30h $P/x $P/x/war3map.w3u $P/per$k/war3map.w3u \
    $P/x/war3map.w3b $P/per$k/war3map.w3b $P/x/war3map.imp $P/per$k/war3map.imp $P/per$k/rec > /dev/null || exit 1
done
for f in war3map.w3u war3map.w3b war3map.imp; do cmp -s $P/per1/$f $P/per2/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done
while IFS=$'\t' read -r r f; do cmp -s $P/per1/rec/$f $P/per2/rec/$f || { echo "$f distinto en dos pasadas"; exit 1; }; done < $P/per1/rec/imports.tsv
R=$P/per1/rec
# Los 48 sonidos al war3map.imp (ruta propia, como los demás de war3mapImported).
python3 -I - $R/../war3map.imp $P/war3map.imp sonidos/v30h > $P/sonidos.tsv <<'E' || exit 1
import struct, sys
from pathlib import Path
imp = Path(sys.argv[1]).read_bytes()
v, n = struct.unpack_from('<II', imp, 0)
nombres = []
i = 8
while i < len(imp):
    j = imp.index(b'\0', i + 1)
    nombres.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
son = sorted(p.name for p in Path(sys.argv[3]).glob('*.mp3'))
assert len(son) == 48
nuevos = ['war3mapImported\\' + s for s in son]
assert not set(nuevos) & set(nombres), set(nuevos) & set(nombres)
extra = b''.join(bytes([13]) + s.encode() + b'\0' for s in nuevos)
Path(sys.argv[2]).write_bytes(struct.pack('<II', v, n + len(nuevos)) + imp[8:] + extra)
for s in son:
    print('war3mapImported\\' + s + '\t' + sys.argv[3] + '/' + s)
E
# Script.
DUR=sonidos/v30h/duraciones.tsv
python3 -I scripts/v30h.py v30g/war3map.j $N/war3map.j $DUR || exit 1
python3 -I scripts/v30h.py v30g/war3map.j $P/dos.j $DUR > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
python3 -I scripts/lan_v30h.py $N/war3map.j $N-lan/war3map.j || exit 1
for j in $N/war3map.j $N-lan/war3map.j; do
  bash -c "$PJ $j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $j" | tail -8; exit 1; }
done
# Mapas.
for V in $N $N-lan; do
  O=TerrainDev-Titulo-$V.w3x
  python3 -I scripts/nombre_version.py $P/x/war3map.wts $P/$V.wts $V || exit 1
  cur=$B; k=0
  # Cada paso deja una copia entera del mapa: se borra la anterior (sólo las de $P).
  add() { k=$((k+1)); $W mpq add $cur "$1" --file "$2" -o $P/$V-c$k.w3x > /dev/null || exit 1
    case $cur in $P/*) rm -f -- $cur;; esac; cur=$P/$V-c$k.w3x; }
  { echo "war3map.j	$V/war3map.j"; echo "war3map.wts	$P/$V.wts"; echo "war3map.w3u	$R/../war3map.w3u"
    echo "war3map.w3b	$R/../war3map.w3b"; echo "war3map.imp	$P/war3map.imp"
    while IFS=$'\t' read -r r f; do echo "$r	$R/$f"; done < $R/imports.tsv; cat $P/sonidos.tsv; } > $P/$V-lista.tsv
  while IFS=$'\t' read -r r f; do add "$r" "$f"; done < $P/$V-lista.tsv
  { head -c 512 $B; tail -c +513 $cur; } > $O
  rm -f -- $cur
  while IFS=$'\t' read -r r f; do
    $W extract $O "$r" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$V: reextracción de $r distinta"; exit 1; }
  done < $P/$V-lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
lista=[l.split('\t')[0] for l in open('$P/$V-lista.tsv',encoding='utf-8').read().splitlines()]
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
cambian={'war3map.j','war3map.wts','war3map.w3u','war3map.w3b','war3map.imp'}
assert dif==cambian,(sorted(dif^cambian))
assert d['OnlyInA']==[] and sorted(d['OnlyInB'])==sorted(set(lista)-cambian),(d['OnlyInA'],len(d['OnlyInB']))
print('$V: cambian',len(dif),'y entran',len(d['OnlyInB']))" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  ls -l $O | awk '{print $5, $9}'
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-$N-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-$N-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > $N-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' $N-lan/map.cfg
cp $R/peruano.json $N/peruano.json
rm -rf -- $P
echo salida 0
