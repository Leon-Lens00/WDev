#!/bin/bash
# v24p-prueba (25/11/2026): v24p con el registro de v24n-prueba (lat/v24n-1.txt; sin el muestreo del indicador).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
L=$WC/CustomMapData/lat; ls $L/v24n-*.txt > /dev/null 2>&1 && gio trash $L/v24n-*.txt
O=$M/v24p-prueba; mkdir -p $O
cp $M/TerrainDev-Titulo-v24p-prueba.w3x $WC/Maps/Test/DevMission-v24p-prueba.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v24p-prueba.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
