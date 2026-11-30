#!/bin/bash
# v24r (26/11/2026): 7 tiers en armas (T6 naranja, T7 rojo, 7 armas T7) y mutaciones a 7 niveles.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v24r-intro-original; mkdir -p $O
cp $M/TerrainDev-Titulo-v24r-intro-original.w3x $WC/Maps/Test/DevMission-v24r-intro-original.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v24r-intro-original.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
