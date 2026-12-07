#!/bin/bash
# v28q (30/11/2026): Raising Heart al tamaño del original, pasivas sólo por disparo, Plumas con Icarus Dive, Fénix oculto en el huevo.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
L=$WC/CustomMapData/lat; ls $L/v28q-1.txt > /dev/null 2>&1 && gio trash $L/v28q-1.txt
O=$M/v28q-prueba; mkdir -p $O
cp $M/TerrainDev-Titulo-v28q-prueba.w3x $WC/Maps/Test/DevMission-v28q-prueba.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v28q-prueba.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
