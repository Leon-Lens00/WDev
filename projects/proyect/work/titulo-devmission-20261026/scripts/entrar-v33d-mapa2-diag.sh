#!/bin/bash
# Diagnóstico v33d: mapa 2 con registro de las últimas funciones (CustomMapData/lat/v33d-mapa2-diag.txt).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
L=$WC/CustomMapData/lat/v33d-mapa2-diag.txt; [ -f $L ] && gio trash $L
O=$M/v33d-mapa2-diag; mkdir -p $O
cp $M/TerrainDev-Titulo-v33d-mapa2-diag.w3x $WC/Maps/Test/DevMission-v33d-mapa2-diag.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v33d-mapa2-diag.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
