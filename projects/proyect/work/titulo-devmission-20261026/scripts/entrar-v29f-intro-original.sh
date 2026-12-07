#!/bin/bash
# v29f: Yetix rehecho (Q cubos, W muro, E Yetix volador, R ampliada, Señuelo deslizante); -pj 7 en las de prueba.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v29f-intro-original; mkdir -p $O
cp $M/TerrainDev-Titulo-v29f-intro-original.w3x $WC/Maps/Test/DevMission-v29f-intro-original.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v29f-intro-original.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
