#!/usr/bin/env python3
"""v27n (29/11/2026): músicas al mismo nivel por energía media (RMS sin ponderar), no por LUFS.

Leon: "las musicas que agregamos ultimo suenan muy bajo verifiquemos que todos esten a un promedio de sonido para que
musicas que por defecto tengan un audio bajo se suban mas y esten a nivel de las demas".
Medido en v27m: todas a −9,0..−9,2 LUFS (v26p), pero OleadaTema15-17 tienen 5-8 dB menos de graves y más agudos; la
ponderación K de LUFS cuenta de más los agudos y quedaron 1,1-1,7 dB por debajo en energía media (−13,4..−14,0 frente a
−12,4 de mediana de los temas 1-14). IntroCancion −13,9 y PresTema −15,5.
Objetivo (RMS medio de ffmpeg volumedetect, todo el archivo):
- OleadaTema15/16/17 desde musica-v26p/origen: −12,4 dB (suenan con volumen 113 como las demás).
- IntroCancion (PlayMusic, grupo de música a 1) y PresTema (volumen por defecto 127), desde los del mapa: −13,4 dB, el
  nivel efectivo de los temas a volumen 113/127 (−1 dB).
Ganancia y limitador de picos a −1 dB (hasta 6 pasadas, ±0,15 dB medidos sobre el MP3 final); MP3 estéreo 44,1 kHz 128 kbps sin metadatos.
Uso: musica_v27n.py DIR_ORIGEN_V26P DIR_IMPORTS_MAPA DIR_SALIDA   (ffmpeg en el PATH)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ORI, MAPA, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
TP = -1.0
PISTAS = [(ORI / f'OleadaTema{i}.mp3', f'OleadaTema{i}.mp3', -12.4) for i in (15, 16, 17)] + \
         [(MAPA / 'IntroCancion.mp3', 'IntroCancion.mp3', -13.4), (MAPA / 'PresTema.mp3', 'PresTema.mp3', -13.4)]


def pcm_de(f, filtro):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-af', filtro, '-ar', '44100', '-ac', '2',
                           '-f', 'f32le', '-'], check=True, capture_output=True).stdout


def rms(pcm):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-', '-af',
                        'volumedetect', '-f', 'null', '-'], input=pcm, check=True, capture_output=True)
    t = r.stderr.decode()
    return float(re.search(r'mean_volume: (-?[0-9.]+)', t).group(1)), float(re.search(r'max_volume: (-?[0-9.]+)', t).group(1))


salida = []
for f, nombre, obj in PISTAS:
    antes = rms(pcm_de(f, 'anull'))[0]
    g = obj - antes
    dst = OUT / nombre
    for _ in range(6):
        pcm = pcm_de(f, f'volume={g:.2f}dB,alimiter=limit={10 ** (TP / 20):.4f}:attack=5:release=60:level=disabled')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-',
                        '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', '128k', str(dst)], input=pcm, check=True)
        final = rms(pcm_de(dst, 'anull'))
        if abs(obj - final[0]) <= 0.15:
            break
        g += obj - final[0]
    else:
        sys.exit(f'{nombre}: no llega a {obj} ({final[0]})')
    salida.append({'archivo': nombre, 'rms_antes': antes, 'rms': final[0], 'pico': final[1], 'ganancia': round(g, 2)})
    print(f'{nombre}: {antes:.1f} -> {final[0]:.1f} dB (ganancia {g:.2f} dB, pico {final[1]:.1f})')
(OUT / 'musica.json').write_text(json.dumps(salida, indent=1, ensure_ascii=False) + '\n')
