#!/bin/bash
# v34w: tienda en el menú de escenarios (botón abajo a la derecha) y R con 4 niveles (recarga 90-45 s, 50 de maná).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v34w-8; mkdir -p $O
cp $M/TerrainDev-Titulo-v34w-8.w3x $WC/Maps/Test/DevMission-v34w-8.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v34w-8.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
