#!/bin/bash
# v27m (29/11/2026): voces de los pingüinos desde las descargas de Leon (sólo se leen): mono 44100, ganancia fija hasta
# −11 LUFS (como los peruchos de v23l) y limitador a −1 dB. Salida: DIR/PinguVoz1.mp3 (By_Yeti_Kcharte_vos),
# DIR/PinguVoz2.mp3 (YetixGemi). Uso: pinguinos_v27m.sh DIR
D=$1; mkdir -p "$D" || exit 1
n=1
for a in /home/snz/Descargas/By_Yeti_Kcharte_vos.mp3 /home/snz/Descargas/YetixGemi.mp3; do
  I=$(ffmpeg -nostats -i "$a" -ac 1 -af ebur128 -f null - 2>&1 | grep -A2 'Integrated loudness' | grep -o 'I: *-\?[0-9.]*' | grep -o -- '-\?[0-9.]*$')
  g=$(python3 -I -c "print(f'{-11 - float(\"$I\"):.2f}')")
  ffmpeg -v error -y -i "$a" -ac 1 -ar 44100 -af "volume=${g}dB,alimiter=limit=0.891:attack=5:release=60:level=disabled" \
    -c:a libmp3lame -b:a 128k "$D/PinguVoz$n.mp3" || exit 1
  echo "PinguVoz$n.mp3: $I LUFS, ganancia $g dB"
  n=$((n + 1))
done
