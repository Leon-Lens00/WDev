#!/bin/bash
# v27o (29/11/2026): técnicas 100 % a jefes, portales con tope por equipo, refuerzos a la mitad. Completo, 35 vidas, registro del jefe por jugador (CustomMapData/lat/v27o-registro-j<id>.txt).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v27o-jugadores-registro; mkdir -p $O
LT=$WC/CustomMapData/lat; ls $LT/v27o-registro-*.txt > /dev/null 2>&1 && gio trash $LT/v27o-registro-*.txt
cp $M/TerrainDev-Titulo-v27o-jugadores-registro.w3x $WC/Maps/Test/DevMission-v27o-jugadores-registro.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v27o-jugadores-registro.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
