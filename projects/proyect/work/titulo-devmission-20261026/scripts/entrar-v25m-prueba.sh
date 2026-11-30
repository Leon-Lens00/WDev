#!/bin/bash
# v25m-prueba (26/11/2026): v25m con registro en lat/v25m-1.txt (Rush: manos, cartas, mejoras, arma nueva, pantallas).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
L=$WC/CustomMapData/lat; ls $L/v25m-*.txt > /dev/null 2>&1 && gio trash $L/v25m-*.txt
O=$M/v25m-prueba; mkdir -p $O
cp $M/TerrainDev-Titulo-v25m-prueba.w3x $WC/Maps/Test/DevMission-v25m-prueba.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v25m-prueba.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
