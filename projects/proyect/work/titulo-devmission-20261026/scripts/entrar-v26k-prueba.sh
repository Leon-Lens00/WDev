#!/bin/bash
# v26k (27/11/2026): Costa del Caribe tras VP y diálogos ajustados.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
L=$WC/CustomMapData/lat; ls $L/v26k-*.txt > /dev/null 2>&1 && gio trash $L/v26k-*.txt
O=$M/v26k-prueba; mkdir -p $O
cp $M/TerrainDev-Titulo-v26k-prueba.w3x $WC/Maps/Test/DevMission-v26k-prueba.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v26k-prueba.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
