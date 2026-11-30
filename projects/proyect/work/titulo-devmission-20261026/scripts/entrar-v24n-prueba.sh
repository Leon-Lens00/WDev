#!/bin/bash
# v24n-prueba (25/11/2026): v24n con registro en CustomMapData/lat/v24n-1.txt (indicador de la bolsa, oleadas, escenarios, READY).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
L=$WC/CustomMapData/lat; ls $L/v24n-*.txt > /dev/null 2>&1 && gio trash $L/v24n-*.txt
O=$M/v24n-prueba; mkdir -p $O
cp $M/TerrainDev-Titulo-v24n-prueba.w3x $WC/Maps/Test/DevMission-v24n-prueba.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v24n-prueba.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
