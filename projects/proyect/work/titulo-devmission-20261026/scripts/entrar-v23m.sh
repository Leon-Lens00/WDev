#!/bin/bash
# v23m (24/11/2026): v23l corregida (cargaba con error de objetos); volumen de voces, música y truenos; artillería, élites al 20 % y bonos sobre la base.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v23m; mkdir -p $O
cp $M/TerrainDev-Titulo-v23m.w3x $WC/Maps/Test/DevMission-v23m.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v23m.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
