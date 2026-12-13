#!/bin/bash
# v34s: Q W E R cargadas aparte, técnicas a 8 s y 5 de maná, gotas de vida/maná y Tauren con mejoras propias; -poderes para probarlas.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v34s; mkdir -p $O
cp $M/TerrainDev-Titulo-v34s.w3x $WC/Maps/Test/DevMission-v34s.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v34s.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
