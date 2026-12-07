#!/bin/bash
# 30/11/2026: v27u sin doodads ni destructibles colocados (medir memoria) con MangoHud encima del juego (FPS y memoria del proceso), sin WFE.
# Requiere: sudo pacman -S mangohud lib32-mangohud (el juego es de 32 bits y dibuja con DXVK/Vulkan).
# Uso: entrar-mangohud-v27u-sindecorado.sh   (memoria como la da Proton por defecto, ~4 GB; Leon pidió quitar el tope de 2 GB)
# MangoHud muestra: procmem (memoria residente del proceso) y procmem_virt (direcciones reservadas: lo que choca
# con el tope; bajo Wine incluye reservas propias). Shift_R+F12 oculta/muestra la superposición.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
unset PROTON_FORCE_LARGE_ADDRESS_AWARE
ls /usr/share/vulkan/implicit_layer.d/ 2>/dev/null | grep -qi mangohud || { echo 'MangoHud no está instalado: sudo pacman -S mangohud lib32-mangohud'; exit 1; }
[ -e /usr/lib32/mangohud ] || ls /usr/lib32 | grep -qi mangohud || { echo 'Falta lib32-mangohud (el juego es de 32 bits)'; exit 1; }
export MANGOHUD=1
export MANGOHUD_CONFIG="fps,frametime=0,procmem,procmem_shared=0,procmem_virt,ram,cpu_stats=0,gpu_stats=0,position=top-right,font_size=20,background_alpha=0.4"
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
O=$M/v27u-sindecorado-mangohud; mkdir -p $O
LT=$WC/CustomMapData/lat; ls $LT/v27u-registro-*.txt > /dev/null 2>&1 && gio trash $LT/v27u-registro-*.txt
cp $M/TerrainDev-Titulo-v27u-sindecorado.w3x $WC/Maps/Test/DevMission-v27u-sindecorado.w3x
cmp $M/TerrainDev-Titulo-v27u-sindecorado.w3x $WC/Maps/Test/DevMission-v27u-sindecorado.w3x || exit 1
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v27u-sindecorado.w3x\r\n' > $O/lanzar.bat
echo "Con MangoHud, memoria por defecto de Proton"
# Memoria de war3.exe cada 5 s desde /proc, en $O/memoria.csv (se para sola al cerrar el juego).
[ -f $O/memoria.csv ] && gio trash $O/memoria.csv
python3 -I $M/scripts/memoria-war3.py $O/memoria.csv 5 300 > $O/memoria.log 2>&1 &
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
wait
echo "Memoria guardada en $O/memoria.csv"
