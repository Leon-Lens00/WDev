#!/bin/bash
# v27w (30/11/2026): sin nada de D.O.N (código, objetos e imports); quedan Tauren, Cairne e Ivan. Completo, 35 vidas, registro del jefe por jugador (CustomMapData/lat/v27w-registro-j<id>.txt).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v27w-jugadores-registro; mkdir -p $O
LT=$WC/CustomMapData/lat; ls $LT/v27w-registro-*.txt > /dev/null 2>&1 && gio trash $LT/v27w-registro-*.txt
cp $M/TerrainDev-Titulo-v27w-jugadores-registro.w3x $WC/Maps/Test/DevMission-v27w-jugadores-registro.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v27w-jugadores-registro.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
