#!/bin/bash
# v28s (30/11/2026): el Invoker en la celda 4 (Chaos Meteor, EMP, Tornado, Cataclismo; pasivas Muro de hielo y Sun Strike).
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v28s-jugadores-registro; mkdir -p $O
LT=$WC/CustomMapData/lat; ls $LT/v28s-registro-*.txt > /dev/null 2>&1 && gio trash $LT/v28s-registro-*.txt
cp $M/TerrainDev-Titulo-v28s-jugadores-registro.w3x $WC/Maps/Test/DevMission-v28s-jugadores-registro.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v28s-jugadores-registro.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
