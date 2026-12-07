#!/bin/bash
# v30a-balas-sinpathing: como comparar pero sin SetUnitPathing en el dummy; tiradores donde esté el héroe al minuto.
# MangoHud guarda FPS y tiempo de cuadro en v30a-balas-sinpathing/mangohud/; el registro del mapa queda en CustomMapData/lat.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
L=$WC/CustomMapData/lat; ls $L/v30a-balas-sinpathing.txt > /dev/null 2>&1 && gio trash $L/v30a-balas-sinpathing.txt
O=$M/v30a-balas-sinpathing; mkdir -p $O/mangohud
ls $O/mangohud/*.csv > /dev/null 2>&1 && gio trash $O/mangohud/*.csv
cp $M/TerrainDev-Titulo-v30a-balas-sinpathing.w3x $WC/Maps/Test/DevMission-v30a-balas-sinpathing.w3x
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v30a-balas-sinpathing.w3x\r\n' > $O/lanzar.bat
export MANGOHUD_CONFIG="fps,frametime=0,procmem,procmem_shared=0,procmem_virt,ram,cpu_stats=0,gpu_stats=0,position=top-right,font_size=20,background_alpha=0.4,output_folder=$O/mangohud,autostart_log=1,log_duration=900,log_interval=100"
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
