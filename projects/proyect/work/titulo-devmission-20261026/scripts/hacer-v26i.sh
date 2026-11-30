#!/bin/bash
# v26i (27/11/2026), sobre v26h: puntos del Caribe de Leon (guardado-caribe-1015), caja de élite sólo cargador,
# subfusil 10 / rifle 8 disparos por segundo con rifle a medio cargador y más daño, voladoras alzadas y marca del golem
# (Fountain of Souls de Vinz sin luz, efectos_v26i.cjs). Cambian el j y war3map.imp; nuevos el modelo y Ghost3.blp.
T=/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons; export DOTNET_ROOT=$T/wc3_agent_tools/dotnet; W=$T/wc3ctl-classic-bin/wc3ctl
PJ="$T/wc3_agent_tools/pjass/pjass $T/classic-assets/Scripts/common.j $T/classic-assets/Scripts/Blizzard.j"
S=/tmp/claude-1000/-home-snz-Documentos-ChatGPT-WDev/1c6399dc-8ba7-450e-b373-e3d4d4eef815/scratchpad
P=$S/v26i-hacer
case $P in /tmp/claude-1000/*) [ -d $P ] && rm -rf -- $P;; esac; mkdir -p $P
cd /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
sha256sum -c --quiet <<SUMS || exit 1
f482b8e17cb4ffec6ac9b668b82ec5c2af707d65528fb9349427850329ab43f5  TerrainDev-Titulo-v26h.w3x
c7b1ff1036ccba2c479c14f71a6e2e0c23de0077ce96811e6dcb45e3a51266de  TerrainDev-Titulo-v26h-intro-original.w3x
193675e9212623695398393282c1ac0403993673a45c95e6da57473905d9b48d  TerrainDev-Titulo-v26h-prueba.w3x
SUMS
(cd puntos/guardado-caribe-1015 && sha256sum -c --quiet SHA256SUMS) || exit 1
(cd fuentes/fountain-of-souls && sha256sum -c --quiet SHA256SUMS) || exit 1
python3 -I scripts/puntos_caribe_v26g.py leer puntos/guardado-caribe-1015/war3mapUnits.doo $P/unidades.json > /dev/null || exit 1
cmp -s $P/unidades.json puntos/guardado-caribe-1015/unidades.json || { echo "puntos distintos del guardado"; exit 1; }
# --- marca del golem: dos pasadas iguales, sin luz ---
FX=efectos-v26i/FountainOfSouls.mdx; BLP=fuentes/fountain-of-souls/Ghost3.blp
node scripts/efectos_v26i.cjs "fuentes/fountain-of-souls/Fountain of Souls_opt.mdx" $FX > /dev/null || exit 1
node scripts/efectos_v26i.cjs "fuentes/fountain-of-souls/Fountain of Souls_opt.mdx" $P/fx.mdx > /dev/null && cmp -s $P/fx.mdx $FX || { echo "efecto distinto en dos pasadas"; exit 1; }
python3 -I -c "import sys;b=open(sys.argv[1],'rb').read();assert b[:4]==b'MDLX' and b'LITE' not in b" $FX || exit 1
NFX='war3mapImported\FountainOfSouls.mdx'
for par in "v26h v26i" "v26h-intro-original v26i-intro-original" "v26h-prueba v26i-prueba"; do
  set -- $par; Bv=$1; N=$2
  B=TerrainDev-Titulo-$Bv.w3x; O=TerrainDev-Titulo-$N.w3x; mkdir -p $N
  $W extract $B war3map.j -o $P/base.j > /dev/null && cmp -s $P/base.j $Bv/war3map.j || { echo "$N: la base no coincide con $Bv/war3map.j"; exit 1; }
  for m in "$NFX" Ghost3.blp; do $W extract $B "$m" -o $P/x > /dev/null 2>&1 && { echo "$N: $m ya existe"; exit 1; }; done
  hacer_j() { python3 -I scripts/v26i.py $Bv/war3map.j $P/s.j puntos/guardado-caribe-1015/unidades.json > /dev/null || return 1
    case $N in *-prueba) python3 -I scripts/prueba_v26i.py $P/s.j $1 > /dev/null ;; *) cp $P/s.j $1 ;; esac; }
  hacer_j $N/war3map.j || exit 1
  hacer_j $P/dos.j && cmp -s $P/dos.j $N/war3map.j || { echo "$N: j distinto en dos pasadas"; exit 1; }
  bash -c "$PJ $N/war3map.j" | tail -1 | grep -q '^Parse successful' || { bash -c "$PJ $N/war3map.j" | tail -8; exit 1; }
  $W extract $B war3map.imp -o $P/imp0 > /dev/null || exit 1
  python3 -I - $P/imp0 $N/war3map.imp "$NFX" Ghost3.blp <<'PYEOF' || exit 1
import struct, sys
b = open(sys.argv[1], 'rb').read(); v, n = struct.unpack_from('<II', b)
nuevos = [x.encode('utf-8') for x in sys.argv[3:]]
assert all(b'\0' + x + b'\0' not in b and b'\r' + x + b'\0' not in b for x in nuevos)
open(sys.argv[2], 'wb').write(struct.pack('<II', v, n + len(nuevos)) + b[8:] + b''.join(b'\r' + x + b'\0' for x in nuevos))
PYEOF
  cp $B $P/c0.w3x
  for par2 in "war3map.j|$N/war3map.j" "war3map.imp|$N/war3map.imp" "$NFX|$FX" "Ghost3.blp|$BLP"; do
    m=${par2%%|*}; f=${par2#*|}
    $W mpq add $P/c0.w3x "$m" --file "$f" -o $P/c1.w3x > /dev/null && mv $P/c1.w3x $P/c0.w3x || exit 1
  done
  { head -c 512 $B; tail -c +513 $P/c0.w3x; } > $O
  [ "$(head -c 512 $O | sha256sum)" = "$(head -c 512 $B | sha256sum)" ] || { echo "$N: cabecera"; exit 1; }
  for par2 in "war3map.j|$N/war3map.j" "war3map.imp|$N/war3map.imp" "$NFX|$FX" "Ghost3.blp|$BLP"; do
    m=${par2%%|*}; f=${par2#*|}
    $W extract $O "$m" -o $P/re > /dev/null && cmp -s $P/re "$f" || { echo "$N: reextracción de $m distinta"; exit 1; }
  done
  $W mpq bytes-diff $B $O --json > $P/$N-diff.json || exit 1
  python3 -I - $P/$N-diff.json "$NFX" <<'PYEOF' || exit 1
import json, sys
d = json.load(open(sys.argv[1]))
dif = {x['Name'].casefold() for x in d['Differences']} - {'(attributes)', '(listfile)'}
nuevos = {n.casefold() for n in d['OnlyInB']} - {'(attributes)', '(listfile)'}
assert dif == {'war3map.j', 'war3map.imp'} and nuevos == {sys.argv[2].casefold(), 'ghost3.blp'} and d['OnlyInA'] == [], (dif, nuevos, d['OnlyInA'])
print('difieren', sorted(dif), 'nuevos', sorted(nuevos))
PYEOF
  $W mpq verify $O --json | python3 -I -c "import json,sys;d=json.load(sys.stdin);assert d['UnreadableEntries']==0,d;print('verify', d['ReadableEntries'], 'legibles')" || exit 1
  sha256sum $O
done
WOE=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-woe/pfx/drive_c/WarcraftIII/Maps/Test
for N in v26i v26i-intro-original v26i-prueba; do
  cp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && cmp TerrainDev-Titulo-$N.w3x $WOE/DevMission-$N.w3x && echo "WOE $N: copiado"
done
