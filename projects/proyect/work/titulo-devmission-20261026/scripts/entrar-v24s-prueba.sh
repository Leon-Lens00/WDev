#!/bin/bash
# v24s-prueba (26/11/2026): v24s con registro en lat/v24s-1.txt (subida de cartas T1 en la línea de etapa).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
L=$WC/CustomMapData/lat; ls $L/v24s-*.txt > /dev/null 2>&1 && gio trash $L/v24s-*.txt
O=$M/v24s-prueba; mkdir -p $O
cp $M/TerrainDev-Titulo-v24s-prueba.w3x $WC/Maps/Test/DevMission-v24s-prueba.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v24s-prueba.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
