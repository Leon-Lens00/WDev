#!/bin/bash
# v27l (29/11/2026): W a punto, R con fénix, pasiva de Ivan, jefes a mitad de wave. Completo, sin registros, 35 vidas.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v27l-jugadores; mkdir -p $O
cp $M/TerrainDev-Titulo-v27l-jugadores.w3x $WC/Maps/Test/DevMission-v27l-jugadores.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v27l-jugadores.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
