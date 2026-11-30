#!/bin/bash
# v27q (29/11/2026): jefes +35 % por jugador y +100 por wave; Q y W de Ivan cada 0,5 s. Completo, 35 vidas, registro del jefe por jugador (CustomMapData/lat/v27q-registro-j<id>.txt).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v27q-jugadores-registro; mkdir -p $O
LT=$WC/CustomMapData/lat; ls $LT/v27q-registro-*.txt > /dev/null 2>&1 && gio trash $LT/v27q-registro-*.txt
cp $M/TerrainDev-Titulo-v27q-jugadores-registro.w3x $WC/Maps/Test/DevMission-v27q-jugadores-registro.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v27q-jugadores-registro.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
