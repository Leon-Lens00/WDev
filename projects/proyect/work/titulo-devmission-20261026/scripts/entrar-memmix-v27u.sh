#!/bin/bash
# 30/11/2026: como entrar-wfemix-v27u.sh y además memmix.mix (wfe_mix/memmix.c): cuenta la memoria viva que game.dll pide
# a Storm por archivo .cpp y línea, cada 20 s en C:\WarcraftIII\memmix.csv (copiado a v27u-memmix/). Resumen: memmix_resumen.py.
# Base: v27u-jugadores-registro con WFE cargado SIN abrir WFEApp.exe (Leon), para ver la memoria dentro del
# juego: escribir /fps en la partida; WFE añade "Memory(MB): usado/2048" (FPS Advanced Info). Disable Pause activo (SINGLEPLAYERPAUSE = yes): no se pausa al cambiar de ventana.
# Cómo: el juego carga los .mix de su carpeta al iniciar el sonido (como RenderEdge_Widescreen.mix). WFECargador.mix
# (wfe_mix/cargador.c) sólo carga C:\WFE-mix\WFEDll.dll. C:\WFE-mix se descomprime de /home/snz/Documentos/WFE.zip
# (sha256 2c90cecc…) con FPSADVANCEDINFO = On. El .mix se quita de la carpeta del juego al cerrar, para que los demás
# lanzadores sigan sin WFE. Memoria como la da Proton por defecto (~4 GB); el "/2048" de WFE es fijo en su texto.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern; WC=$R/pfx/drive_c/WarcraftIII; WF=$R/pfx/drive_c/WFE-mix
pgrep -x war3.exe > /dev/null && { echo 'Warcraft III ya está abierto'; exit 1; }
unset PROTON_FORCE_LARGE_ADDRESS_AWARE
Z=/home/snz/Documentos/WFE.zip
echo "2c90cecc2f8e1623ef8df01fab56e1203276b39e52e899592addbee948bb31b1  $Z" | sha256sum -c --quiet || exit 1
MIX=$M/scripts/wfe_mix/WFECargador.mix
echo "8f2c44af5b86854810c0eff9ad2dda1c315c12e7b22474ee628a72af77801385  $MIX" | sha256sum -c --quiet || exit 1
if [ ! -f $WF/WFEDll.dll ]; then
  mkdir -p $WF && python3 -I -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" $Z $WF || exit 1
fi
# Configuración: perfil base con la información avanzada de FPS (memoria) y seleccionado.
sed -i -E "s/^FPSADVANCEDINFO = .*/FPSADVANCEDINFO = On/; s/^SINGLEPLAYERPAUSE = .*/SINGLEPLAYERPAUSE = yes/" $WF/Profiles/WFEConfigBase.ini
grep -q "^FPSADVANCEDINFO = On" $WF/Profiles/WFEConfigBase.ini && grep -q "^SINGLEPLAYERPAUSE = yes" $WF/Profiles/WFEConfigBase.ini || { echo "no se pudo activar FPSADVANCEDINFO/SINGLEPLAYERPAUSE"; exit 1; }
cp $WF/Profiles/WFEConfigBase.ini $WF/Profiles/WFEConfig.ini
sed -E 's/^INDEX = .*/INDEX = 0/; s/^FILE = .*/FILE = WFEConfigBase.ini/' $WF/WFESettingsBase.ini > $WF/WFESettings.ini
O=$M/v27u-memmix; mkdir -p $O
LT=$WC/CustomMapData/lat; ls $LT/v27u-registro-*.txt > /dev/null 2>&1 && gio trash $LT/v27u-registro-*.txt
cp $M/TerrainDev-Titulo-v27u-jugadores-registro.w3x $WC/Maps/Test/DevMission-v27u-jugadores-registro.w3x
cmp $M/TerrainDev-Titulo-v27u-jugadores-registro.w3x $WC/Maps/Test/DevMission-v27u-jugadores-registro.w3x || exit 1
[ -e $WC/WFECargador.mix ] && { echo "ya hay un WFECargador.mix en el juego; se reemplaza"; }
MM=$M/scripts/wfe_mix/memmix.mix
echo "30b7c4d7e5ba152d4dcbfdf852fbda3434998172e44928958d1e51bbabc60117  $MM" | sha256sum -c --quiet || exit 1
cp $MIX $WC/WFECargador.mix || exit 1
cp $MM $WC/memmix.mix || exit 1
[ -f $WC/memmix.csv ] && gio trash $WC/memmix.csv
[ -f $O/memmix.csv ] && gio trash $O/memmix.csv
trap 'rm -f -- "$WC/WFECargador.mix" "$WC/memmix.mix"; [ -f "$WC/memmix.csv" ] && mv -- "$WC/memmix.csv" "$O/memmix.csv"; echo "mix quitados; registro en $O/memmix.csv"' EXIT
printf '@echo off\r\ncd /d C:\\WarcraftIII\r\nstart "" war3.exe -window -loadfile Maps\\Test\\DevMission-v27u-jugadores-registro.w3x\r\n' > $O/lanzar.bat
echo "WFE por .mix; en la partida escribe /fps para ver FPS y Memory(MB)"
[ -f $O/memoria.csv ] && gio trash $O/memoria.csv
python3 -I $M/scripts/memoria-war3.py $O/memoria.csv 5 300 > $O/memoria.log 2>&1 &
python3 -I $M/scripts/lan-run.py $O/lanzar.bat > $O/runtime.log 2>&1
wait
echo "Memoria guardada en $O/memoria.csv"
echo "Resumen: python3 -I $M/scripts/memmix_resumen.py $O/memmix.csv"
