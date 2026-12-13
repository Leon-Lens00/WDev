#!/bin/bash
# v36d-torre (11/12/2026): música de MMX en orden, Sigma en la Torre y tema de jefe en el nivel 5.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v36d-torre; mkdir -p $O
cp $M/TerrainDev-Titulo-v36d-torre.w3x $WC/Maps/Test/DevMission-v36d-torre.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v36d-torre.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
