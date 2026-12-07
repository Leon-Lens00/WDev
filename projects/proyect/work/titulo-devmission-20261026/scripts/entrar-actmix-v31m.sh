#!/bin/bash
# 05/12/2026: v31m-diag con actmix.mix (wfe_mix/actmix.c): cuenta cada 2 s qué partes del motor (game.dll, por .cpp y
# línea) piden y liberan memoria, en C:\WarcraftIII\actmix.csv (movido a v31m-actmix/ al cerrar). Con la traza por
# cuadro de lan-run.py se alinean por hora. Resumen: actmix_resumen.py. El .mix se quita del juego al cerrar.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
MM=$M/scripts/wfe_mix/actmix.mix
echo "8ed6194b10cfd9f67a6299fce98bb416f88c37426da7a84e564a660ce0c6a4b8  $MM" | sha256sum -c --quiet || exit 1
O=$M/v31m-actmix; mkdir -p $O
cp $M/TerrainDev-Titulo-v31m-diag.w3x $WC/Maps/Test/DevMission-v31m-diag.w3x
[ -f $WC/actmix.csv ] && gio trash $WC/actmix.csv
[ -f $O/actmix.csv ] && gio trash $O/actmix.csv
cp $MM $WC/actmix.mix || exit 1
trap 'rm -f -- "$WC/actmix.mix"; [ -f "$WC/actmix.csv" ] && mv -- "$WC/actmix.csv" "$O/actmix.csv"; echo "mix quitado; registro en $O/actmix.csv"' EXIT
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v31m-diag.w3x\r\n' > $O/lanzar.bat
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
echo "Resumen: python3 -I $M/scripts/actmix_resumen.py $O"
