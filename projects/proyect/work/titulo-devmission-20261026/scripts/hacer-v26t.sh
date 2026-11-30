#!/bin/bash
# v26t (27/11/2026), sobre v26s: fondo de la presentación del jefe (fondo, ráfagas, franja, WARNING y rayos) en un solo
# modelo animado JefePresFondo.mdx (jefe_fondo_v26t.py + mdl_a_mdx.cjs), unidad 'upjF' (objetos_v26t.py) y v26t.py.
# Cambian el j, el w3u y el imp; se añade el mdx. Seis variantes; la LAN rehace su map.cfg.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26t-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
e1774ae4180254e8db5766db4b0817d08388b556796d0bae859608a8f3d68615  TerrainDev-Titulo-v26s.w3x
f140bf20d94eb7d7b9887f2424d9976e8629a2f5e6e80a27cef63284ffdcc4bf  TerrainDev-Titulo-v26s-intro-original.w3x
fd488a571b0ef7e667e48977024daa2af4a92bddc14921df9c0141d3025e7407  TerrainDev-Titulo-v26s-prueba.w3x
00564913a41843913aaacec034c21abb64f6dee93a064ee013933e108a029efe  TerrainDev-Titulo-v26s-lan.w3x
319c39db1a3143ca27c2d0ad96f58d5a223bbc9ec7356eb1a506b8c50add51dd  TerrainDev-Titulo-v26s-jugadores.w3x
4f845a5664e11f8a84713ad8596f8a1fe9f3daa2ed83b5995381ae77a3542f45  TerrainDev-Titulo-v26s-jugadores-registro.w3x
SUMS
# --- modelo: dos pasadas iguales ---
mkdir -p v26t
python3 -I scripts/jefe_fondo_v26t.py v26t/JefePresFondo.mdl > /dev/null || exit 1
python3 -I scripts/jefe_fondo_v26t.py $P/b.mdl > /dev/null && cmp -s $P/b.mdl v26t/JefePresFondo.mdl || { echo "mdl distinto en dos pasadas"; exit 1; }
node scripts/mdl_a_mdx.cjs v26t/JefePresFondo.mdl v26t/JefePresFondo.mdx | grep -q '"geosets":36,"geosetAnims":36,"materiales":9' || { echo "mdx"; exit 1; }
node scripts/mdl_a_mdx.cjs v26t/JefePresFondo.mdl $P/b.mdx > /dev/null && cmp -s $P/b.mdx v26t/JefePresFondo.mdx || { echo "mdx distinto en dos pasadas"; exit 1; }
# --- w3u e imp: iguales en las seis bases ---
for Bv in v26s v26s-intro-original v26s-prueba v26s-lan v26s-jugadores v26s-jugadores-registro; do
  for f in war3map.w3u war3map.imp; do
    $W extract TerrainDev-Titulo-$Bv.w3x $f -o $P/$Bv-$f > /dev/null && cmp -s $P/$Bv-$f $P/v26s-$f || { echo "$f de $Bv distinto"; exit 1; }
  done
done
python3 -I scripts/objetos_v26t.py $P/v26s-war3map.w3u v26t/war3map.w3u $P/v26s-war3map.imp v26t/war3map.imp > /dev/null || exit 1
python3 -I scripts/objetos_v26t.py $P/v26s-war3map.w3u $P/b.w3u $P/v26s-war3map.imp $P/b.imp > /dev/null || exit 1
cmp -s $P/b.w3u v26t/war3map.w3u && cmp -s $P/b.imp v26t/war3map.imp || { echo "objetos distintos en dos pasadas"; exit 1; }
printf '%s\t%s\n' war3map.w3u v26t/war3map.w3u war3map.imp v26t/war3map.imp 'war3mapImported\JefePresFondo.mdx' v26t/JefePresFondo.mdx > $P/lista.tsv
for par in "v26s v26t" "v26s-intro-original v26t-intro-original" "v26s-prueba v26t-prueba" "v26s-lan v26t-lan" \
           "v26s-jugadores v26t-jugadores" "v26s-jugadores-registro v26t-jugadores-registro"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  python3 -I scripts/v26t.py $Bv/war3map.j $N/war3map.j > /dev/null || exit 1
  python3 -I scripts/v26t.py $Bv/war3map.j $P/dos.j > /dev/null && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W mpq add $B war3map.j --file $N/war3map.j -o $P/c0.w3x > /dev/null || exit 1
  while IFS=$'\t' read -r n f; do
    $W mpq add $P/c0.w3x "$n" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || { echo "no se pudo añadir $n"; exit 1; }
  done < $P/lista.tsv
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  $W extract $O war3map.j -o $P/re > /dev/null && cmp -s $P/re $N/war3map.j || { echo "$N: reextracción del j distinta"; exit 1; }
  while IFS=$'\t' read -r n f; do
    $W extract $O "$n" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción de $n distinta"; exit 1; }
  done < $P/lista.tsv
  $W mpq bytes-diff $B $O --json | python3 -I -c "
import json,sys;d=json.load(sys.stdin)
dif={x['Name'] for x in d['Differences']}-{'(attributes)','(listfile)'}
nuevos={x if isinstance(x,str) else x.get('Name') for x in d['OnlyInB']}
assert dif=={'war3map.j','war3map.w3u','war3map.imp'} and d['OnlyInA']==[] and nuevos=={'war3mapImported\\\\JefePresFondo.mdx'},(dif,d['OnlyInA'],nuevos)
print('difieren j, w3u e imp; nuevo el mdx')" || exit 1
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
Y=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/Tools/YDWE
mkdir -p $P/lanx; $W mpq extract-all TerrainDev-Titulo-v26t-lan.w3x -o $P/lanx > /dev/null || exit 1
python3 -I ../negro-terreno-20261026/scripts/ydhost_mapcfg.py TerrainDev-Titulo-v26t-lan.w3x $P/lanx \
  $Y/compiler/jass/24/common.j $Y/compiler/jass/24/blizzard.j > v26t-lan/map.cfg || exit 1
grep '^map_size\|^map_sha1' v26t-lan/map.cfg
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26t v26t-intro-original v26t-prueba v26t-jugadores v26t-jugadores-registro; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
