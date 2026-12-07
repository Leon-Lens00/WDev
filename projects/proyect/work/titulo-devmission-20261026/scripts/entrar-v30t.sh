#!/bin/bash
# v30t: Evo enemiga 2+2+2+2 con conducta, tarjetas en columna, 3 tarjetas de armas, misiones que se encogen a la derecha, listos 5 s.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v30t; mkdir -p $O
cp $M/TerrainDev-Titulo-v30t.w3x $WC/Maps/Test/DevMission-v30t.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v30t.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
