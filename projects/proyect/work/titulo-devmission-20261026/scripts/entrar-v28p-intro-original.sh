#!/bin/bash
# v28p (30/11/2026): Raising Heart de Ivan, Plumas ardientes y Renacer del Fénix, escudo en dumi y panel de selección.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v28p-intro-original; mkdir -p $O
cp $M/TerrainDev-Titulo-v28p-intro-original.w3x $WC/Maps/Test/DevMission-v28p-intro-original.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v28p-intro-original.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
