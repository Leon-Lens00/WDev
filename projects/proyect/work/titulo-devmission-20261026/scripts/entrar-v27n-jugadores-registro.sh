#!/bin/bash
# v27n (29/11/2026): música +35 % y temas igualados. Completo, 35 vidas, registro del jefe por jugador (CustomMapData/lat/v27n-registro-j<id>.txt).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v27n-jugadores-registro; mkdir -p $O
LT=$WC/CustomMapData/lat; ls $LT/v27n-registro-*.txt > /dev/null 2>&1 && gio trash $LT/v27n-registro-*.txt
cp $M/TerrainDev-Titulo-v27n-jugadores-registro.w3x $WC/Maps/Test/DevMission-v27n-jugadores-registro.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v27n-jugadores-registro.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
