#!/bin/bash
# 28/11/2026: v26u-jugadores-registro con WFE (Warcraft Feature Extender, /home/snz/Documentos/WFE.zip de Leon,
# sha256 2c90cecc…) para ver la memoria dentro del juego (Display > FPS Advanced Info: "Memory(MB): usado/tope").
# Uso: entrar-wfe-v26u.sh 2   -> tope de 2 GB como war3.exe en Windows (PROTON_FORCE_LARGE_ADDRESS_AWARE=0)
#      entrar-wfe-v26u.sh 4   -> 4 GB, lo que Proton da por defecto (forcelgadd, WINE_LARGE_ADDRESS_AWARE=1)
# WFE se descomprime una vez en C:\WFE del prefijo de prueba (aparte de la carpeta del juego, como pide su autor).
# Se abre WFEApp; desde allí: Game Path C:\WarcraftIII\war3.exe, argumentos de abajo, FPS Advanced Info On y Launch.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
case "$1" in 2) export PROTON_FORCE_LARGE_ADDRESS_AWARE=0;; 4) export PROTON_FORCE_LARGE_ADDRESS_AWARE=1;; *) echo "uso: $0 2|4"; exit 1;; esac
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII; WF=$R/pfx/drive_c/WFE
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
Z=/home/snz/Documentos/WFE.zip
echo "2c90cecc2f8e1623ef8df01fab56e1203276b39e52e899592addbee948bb31b1  $Z" | sha256sum -c --quiet || exit 1
[ -f $WF/WFEApp.exe ] || { mkdir -p $WF && python3 -I -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" $Z $WF || exit 1; }
O=$M/v26u-wfe-$1gb; mkdir -p $O
LT=$WC/CustomMapData/lat; ls $LT/v26u-registro-*.txt > /dev/null 2>&1 && gio trash $LT/v26u-registro-*.txt
cp $M/TerrainDev-Titulo-v26u-jugadores-registro.w3x $WC/Maps/Test/DevMission-v26u-jugadores-registro.w3x
cmp $M/TerrainDev-Titulo-v26u-jugadores-registro.w3x $WC/Maps/Test/DevMission-v26u-jugadores-registro.w3x || exit 1
printf '@echo off\r\ncd /d C:\\WFE\r\nstart "" WFEApp.exe\r\n' > $O/lanzar.bat
echo "Tope de memoria: $1 GB. En WFE:"
echo "  Game Path:        C:\\WarcraftIII\\war3.exe"
echo "  Launch Arguments: -window -loadfile Maps\\Test\\DevMission-v26u-jugadores-registro.w3x"
echo "  Display: FPS Advanced Info On, y Launch"
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
