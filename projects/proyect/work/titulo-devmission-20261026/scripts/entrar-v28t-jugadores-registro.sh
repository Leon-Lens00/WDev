#!/bin/bash
# v28t: efectos del Invoker como en DotA (meteoro rojo, giro en el tornado, muro azulado, ondas ×4).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v28t-jugadores-registro; mkdir -p $O
LT=$WC/CustomMapData/lat; ls $LT/v28t-registro-*.txt > /dev/null 2>&1 && gio trash $LT/v28t-registro-*.txt
cp $M/TerrainDev-Titulo-v28t-jugadores-registro.w3x $WC/Maps/Test/DevMission-v28t-jugadores-registro.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v28t-jugadores-registro.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
