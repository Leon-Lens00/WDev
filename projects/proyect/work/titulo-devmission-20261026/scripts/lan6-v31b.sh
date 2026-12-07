#!/bin/bash
# Partida de 6 en LAN con v31b-lan (huecos rojo, azul, verde azulado, morado, amarillo y naranja; gris claro y verde
# cerrados en v31b-6j/map.cfg). "-registro" en cada cliente escribe CustomMapData/lat/v31b-lan-j<id>.txt (ids 0-5).
# ydhost y seis clientes en los espacios 6-11, sin entradas automáticas. Al cerrarse las seis ventanas cierra ydhost,
# devuelve ydhost.cfg y map.cfg y manda la copia del mapa a la papelera.
S=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026/scripts
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026; L=$M/v31b-6j/lan
R=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern
Y=$R/pfx/drive_c/Tools/YDWE/plugin/ydhost; MT=$R/pfx/drive_c/WarcraftIII/Maps/Test
mkdir -p $L; LOG=$Y/log/ydhost.log-$(date +%m-%d).log
vivos(){ for p in $(pgrep -f 'runtimes.*wineserver'); do grep -qa 'proton-ydwe-modern' /proc/$p/environ && echo $p; done; }
juegos(){ hyprctl clients -j | python3 -I -c "import json,sys;print(sum(c['title']=='Warcraft III' for c in json.load(sys.stdin)))"; }
[ "$(juegos)" = 0 ] || { echo "Ya hay una ventana de Warcraft III abierta"; exit 6; }
[ -n "$(vivos)" ] && { echo "El prefijo de YDWE sigue abierto (wineserver vivo); espera a que cierre"; exit 4; }
:
cp -p $Y/ydhost.cfg $L/ydhost.cfg.orig; cp -p $Y/map.cfg $L/map.cfg.orig
restaurar(){ cp -p $L/ydhost.cfg.orig $Y/ydhost.cfg; cp -p $L/map.cfg.orig $Y/map.cfg; [ -f $MT/DevMission-v31b-6j.w3x ] && gio trash $MT/DevMission-v31b-6j.w3x; }
trap restaurar EXIT
LT=$R/pfx/drive_c/WarcraftIII/CustomMapData/lat; ls $LT/v31b-lan-*.txt > /dev/null 2>&1 && gio trash $LT/v31b-lan-*.txt
cp $M/TerrainDev-Titulo-v31b-lan.w3x $MT/DevMission-v31b-6j.w3x
cp $M/v31b-6j/map.cfg $Y/map.cfg
sed -i 's#^bot_mappath = .*#bot_mappath = Maps\\\\Test\\\\DevMission-v31b-6j.w3x#; s#^bot_defaultgamename = .*#bot_defaultgamename = DevMission-v31b-6j#; s#^bot_autostart_players = .*#bot_autostart_players = 6#' $Y/ydhost.cfg
grep -q '^bot_autostart_players = 6' $Y/ydhost.cfg || { echo 'ydhost.cfg sin autostart de 6'; exit 7; }
cat > $L/lanzar.bat <<'B'
@echo off
cd /d C:\Tools\YDWE\plugin\ydhost
start "" ydhost.exe
ping -n 3 127.0.0.1 >nul
start "" C:\Tools\YDWE\YDWE.exe -war3 -auto -closew2l
ping -n 9 127.0.0.1 >nul
start "" C:\Tools\YDWE\YDWE.exe -war3 -auto -closew2l
ping -n 9 127.0.0.1 >nul
start "" C:\Tools\YDWE\YDWE.exe -war3 -auto -closew2l
ping -n 9 127.0.0.1 >nul
start "" C:\Tools\YDWE\YDWE.exe -war3 -auto -closew2l
ping -n 9 127.0.0.1 >nul
start "" C:\Tools\YDWE\YDWE.exe -war3 -auto -closew2l
ping -n 9 127.0.0.1 >nul
start "" C:\Tools\YDWE\YDWE.exe -war3 -auto -closew2l
B
L0=$(wc -l < $LOG 2>/dev/null || echo 0)
python3 -I "$S/lan-run.py" "$L/lanzar.bat" > $L/runtime.log 2>&1 &
for i in $(seq 1 210); do n=$(juegos); [ "$n" -ge 6 ] && break; sleep 1; done
echo "ventanas de juego: $n"
python3 -I -c "
import json,subprocess
c=[x for x in json.loads(subprocess.check_output(['hyprctl','clients','-j'])) if x['title']=='Warcraft III']
c.sort(key=lambda x:x['pid'])
for x in c: print(x['address'])" > $L/ventanas.txt
k=6; ws=""
while read -r w; do [ -n "$w" ] && hyprctl dispatch "hl.dsp.window.move({workspace=\"$k\", window=\"address:$w\"})" >/dev/null; ws="$w $ws"; k=$((k+1)); done < $L/ventanas.txt
hyprctl dispatch "hl.dsp.workspace.move({id=\"7\", monitor=\"HDMI-A-1\"})" >/dev/null 2>&1
for w in $ws; do hyprctl dispatch "hl.dsp.focus({window=\"address:$w\"})" >/dev/null; hyprctl dispatch "hl.dsp.window.fullscreen()" >/dev/null; sleep 0.5; done
echo "Clientes en los espacios 6 (rojo) a 11 (naranja) por orden de entrada. Cierra las seis partidas para terminar."
# Sólo avisa cuando ydhost empieza la carga con los seis (líneas nuevas del registro de hoy).
for i in $(seq 1 180); do tail -n +$((L0+1)) $LOG 2>/dev/null | grep -q 'started loading with 6' 2>/dev/null && { echo "partida cargando con 6 jugadores"; break; }; sleep 1; done
while [ "$(juegos)" != 0 ]; do sleep 2; done
for p in $(pgrep -f 'war3.exe|ydhost.exe'); do grep -qa proton-ydwe-modern /proc/$p/environ && kill -TERM $p; done
sleep 3
for p in $(pgrep -f 'steam.exe cmd /c'); do grep -qa proton-ydwe-modern /proc/$p/environ && kill -TERM $p; done
echo "fin: ydhost cerrado y configuración original devuelta"
