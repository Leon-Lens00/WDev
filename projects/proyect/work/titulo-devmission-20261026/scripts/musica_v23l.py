#!/usr/bin/env python3
"""v23l (24/11/2026): las 10 músicas de oleada (OleadaTema1..10.mp3 de v23k) a la misma sonoridad.

Leon: "hay musicas que tienen promedio un audio mas altos que otros, ajustaremos eso para que esten al nivel" y "bajar
un 10% a la musica". Medidas en v23k: de −9,11 (tema 3) a −5,50 LUFS (tema 4); el j las compensaba a ojo con
volúmenes 48-64. Aquí todas quedan a −8,7 LUFS (ganancia fija y limitador de picos a −1 dB, hasta 4 pasadas como
peruchos_v23k.py) y el j las pone todas al mismo volumen (v23l.py: 58 = 64 × 0,9).
MP3 estéreo 44,1 kHz 128 kbps como las originales, sin metadatos.
Uso: musica_v23l.py DIR_ORIGEN DIR_SALIDA   (python con numpy; ffmpeg en el PATH)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ORI, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
OBJ, TP = -8.7, -1.0


def sonoridad(args):
    r = subprocess.run(['ffmpeg', '-hide_banner', *args, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
                       check=True, capture_output=True)
    return json.loads(re.findall(r'\{[^{}]*\}', r.stderr.decode())[-1])


salida = []
for i in range(1, 11):
    f = ORI / f'OleadaTema{i}.mp3'
    antes = float(sonoridad(['-i', str(f)])['input_i'])
    g = OBJ - antes
    for _ in range(4):
        filtro = f'volume={g:.2f}dB,alimiter=limit={10 ** (TP / 20):.4f}:attack=5:release=60:level=disabled'
        pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-af', filtro, '-ar', '44100', '-ac', '2',
                              '-f', 'f32le', '-'], check=True, capture_output=True).stdout
        r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-', '-af',
                            'loudnorm=print_format=json', '-f', 'null', '-'], input=pcm, check=True, capture_output=True)
        m = json.loads(re.findall(r'\{[^{}]*\}', r.stderr.decode())[-1])
        falta = OBJ - float(m['input_i'])
        if abs(falta) <= 0.3:
            break
        g += falta
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-',
                    '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libmp3lame',
                    '-b:a', '128k', '-id3v2_version', '0', '-write_xing', '0', str(OUT / f.name)],
                   input=pcm, check=True, capture_output=True)
    salida.append({'archivo': f.name, 'lufs_antes': antes, 'lufs': float(m['input_i']), 'pico': float(m['input_tp']),
                   'ganancia': round(g, 2)})
    print(json.dumps(salida[-1]))
(OUT / 'musica.json').write_text(json.dumps(salida, indent=1))
