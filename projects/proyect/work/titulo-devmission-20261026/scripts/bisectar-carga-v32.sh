#!/bin/bash
# 06/12/2026: busca la primera versión entre v32k (cargó el 05/12) y v32x (se cierra al terminar de cargar) que se
# cierra. Búsqueda binaria: abre cada mapa, espera hasta 90 s y anota CIERRE (aparece BlizzardError.exe o war3.exe
# termina) o CARGA (sigue vivo a los 90 s). Captura de pantalla a los 15, 30 y 60 s. Cierra el juego tras cada prueba.
# Uso: bisectar-carga-v32.sh            (binaria entre v32k y v32x)
#      bisectar-carga-v32.sh v32n v32t  (sólo esas versiones)
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
O=$M/diag-carga-v32; mkdir -p $O
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
vivos(){ for p in $(pgrep -f 'runtimes.*wineserver'); do grep -qa 'proton-ydwe-modern' /proc/$p/environ 2>/dev/null && echo $p; done; }
cerrar(){
  pkill -x war3.exe; pkill -f 'BlizzardError.exe'
  for i in $(seq 1 30); do [ -z "$(vivos)" ] && break; sleep 1; done
  pkill -9 -x war3.exe 2>/dev/null; pkill -9 -f 'BlizzardError.exe' 2>/dev/null
  for i in $(seq 1 30); do [ -z "$(vivos)" ] && break; sleep 1; done
}
prueba(){
  local V=$1 r=CARGA t visto=0
  [ -f $M/TerrainDev-Titulo-$V.w3x ] || { echo "$V: no existe"; return 2; }
  [ -z "$(vivos)" ] || { echo "el prefijo sigue abierto"; exit 4; }
  local D=$O/$V; mkdir -p $D
  cp $M/TerrainDev-Titulo-$V.w3x $WC/Maps/Test/Diag-$V.w3x
  printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\Diag-%s.w3x\r\n' $V > $D/lanzar.bat
  RASTREO=$D/rastreo python3 -I $M/scripts/lan-run.py $D/lanzar.bat > $D/runtime.log 2>&1 &
  local L=$!
  for t in $(seq 1 90); do
    sleep 1
    pgrep -x war3.exe > /dev/null && visto=1
    case $t in 15|30|60) grim $D/captura-$t.png 2>/dev/null;; esac
    if pgrep -f 'BlizzardError.exe' > /dev/null; then r="CIERRE (error a los $t s)"; grim $D/captura-error.png 2>/dev/null; break; fi
    if [ $visto = 1 ] && ! pgrep -x war3.exe > /dev/null; then r="CIERRE (war3 terminó a los $t s)"; break; fi
  done
  [ $visto = 0 ] && r="NO ARRANCÓ"
  cerrar; wait $L 2>/dev/null
  rm -f $WC/Maps/Test/Diag-$V.w3x
  echo "$(date +%H:%M:%S) $V $r" | tee -a $O/resultado.txt
  case $r in CARGA) return 0;; CIERRE*) return 1;; *) return 2;; esac
}
if [ $# -gt 0 ]; then for V in "$@"; do prueba $V; done; exit 0; fi
L=(v32k v32l v32m v32n v32o v32p v32q v32r v32s v32t v32u v32v v32w v32x)
bien=0; mal=13
echo "$(date '+%d/%m %H:%M') búsqueda binaria v32k (carga) .. v32x (se cierra)" >> $O/resultado.txt
while [ $((mal - bien)) -gt 1 ]; do
  m=$(( (bien + mal) / 2 ))
  prueba ${L[$m]}; e=$?
  if [ $e = 0 ]; then bien=$m; elif [ $e = 1 ]; then mal=$m; else echo "resultado dudoso en ${L[$m]}; paro"; exit 3; fi
done
echo "primera que se cierra: ${L[$mal]} (la anterior ${L[$bien]} carga)" | tee -a $O/resultado.txt
