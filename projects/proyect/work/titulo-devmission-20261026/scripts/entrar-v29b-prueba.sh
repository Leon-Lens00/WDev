#!/bin/bash
# v29b: 8 barriles explosivos alrededor de la torreta del Soldado y retrato con la secuencia Portrait del juego.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
L=$WC/CustomMapData/lat; ls $L/v29b-1.txt > /dev/null 2>&1 && gio trash $L/v29b-1.txt
O=$M/v29b-prueba; mkdir -p $O
cp $M/TerrainDev-Titulo-v29b-prueba.w3x $WC/Maps/Test/DevMission-v29b-prueba.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v29b-prueba.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
