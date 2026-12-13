#!/bin/bash
# v34t: cargadas ×5 de la normal, normales a 10 de maná, Tauren con espíritus más rápidos y niveles propios en todos; -poderes para probarlas.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v34t-8; mkdir -p $O
cp $M/TerrainDev-Titulo-v34t-8.w3x $WC/Maps/Test/DevMission-v34t-8.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v34t-8.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
