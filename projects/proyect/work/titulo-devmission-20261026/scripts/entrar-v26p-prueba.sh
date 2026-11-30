#!/bin/bash
# v26p (27/11/2026): borde de la selva, modo en la selección, músicas de 9 mapas, Heat Capacity, Tus mejoras sin máximos.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
L=$WC/CustomMapData/lat; ls $L/v26p-*.txt > /dev/null 2>&1 && gio trash $L/v26p-*.txt
O=$M/v26p-prueba; mkdir -p $O
cp $M/TerrainDev-Titulo-v26p-prueba.w3x $WC/Maps/Test/DevMission-v26p-prueba.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v26p-prueba.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
