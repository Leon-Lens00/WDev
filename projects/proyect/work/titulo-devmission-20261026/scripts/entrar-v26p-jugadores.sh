#!/bin/bash
# v26p-jugadores (27/11/2026): v26p completo desde el inicio, sin registros, 35 vidas (prueba con jugadores reales).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v26p-jugadores; mkdir -p $O
cp $M/TerrainDev-Titulo-v26p-jugadores.w3x $WC/Maps/Test/DevMission-v26p-jugadores.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v26p-jugadores.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
