#!/bin/bash
# v29b: 8 barriles explosivos alrededor de la torreta del Soldado y retrato con la secuencia Portrait del juego.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v29b-jugadores-registro; mkdir -p $O
LT=$WC/CustomMapData/lat; ls $LT/v29b-registro-*.txt > /dev/null 2>&1 && gio trash $LT/v29b-registro-*.txt
cp $M/TerrainDev-Titulo-v29b-jugadores-registro.w3x $WC/Maps/Test/DevMission-v29b-jugadores-registro.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v29b-jugadores-registro.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
