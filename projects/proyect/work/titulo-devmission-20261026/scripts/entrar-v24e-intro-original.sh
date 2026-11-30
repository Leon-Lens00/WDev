#!/bin/bash
# v24e-intro-original (25/11/2026): diálogo Cairne-Tauren al llegar al mapa; la oleada 1 espera a que acabe.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v24e-intro-original; mkdir -p $O
cp $M/TerrainDev-Titulo-v24e-intro-original.w3x $WC/Maps/Test/DevMission-v24e-intro-original.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v24e-intro-original.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
