#!/bin/bash
# v32x-diag: v32x con registro de cada paso de la carga. Al cerrarse el juego muestra la última marca.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v32x-diag; mkdir -p $O
LT=$WC/CustomMapData/lat; [ -f $LT/v32x-diag.txt ] && gio trash $LT/v32x-diag.txt
cp $M/TerrainDev-Titulo-v32x-diag.w3x $WC/Maps/Test/DevMission-v32x-diag.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v32x-diag.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
if [ -f $LT/v32x-diag.txt ]; then
  cp $LT/v32x-diag.txt $O/registro-$(date +%H%M%S).txt
  echo "Última marca:"; grep -o 'Preload( "[^"]*" )' $LT/v32x-diag.txt
else
  echo "Sin registro: se cerró antes de la primera marca (antes de main)."
fi
