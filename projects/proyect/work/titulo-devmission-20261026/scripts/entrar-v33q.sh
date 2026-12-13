#!/bin/bash
# v33q: los 3 jefes llaman refuerzos y abren portales de cualquier otro mapa; 2 waves de 3 jefes, final directo al cuadro.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v33q; mkdir -p $O
cp $M/TerrainDev-Titulo-v33q.w3x $WC/Maps/Test/DevMission-v33q.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v33q.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
