#!/usr/bin/env python3
"""v26p (27/11/2026): las pistas nuevas de Leon (musica-v26p/origen) al nivel de las músicas del mapa.

Mismo método que musica_v23l.py: −8,7 LUFS integrados (ganancia y limitador de picos a −1 dB, hasta 4 pasadas), MP3
estéreo 44,1 kHz 128 kbps sin metadatos. En el j suenan como las demás (volumen 84, tono 1,07, en bucle).
Uso: musica_v26p.py DIR_ORIGEN DIR_SALIDA   (ffmpeg en el PATH)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ORI, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
OBJ, TP = -8.7, -1.0
NOMBRES = [f'OleadaTema{i}.mp3' for i in range(11, 18)] + ['DialogoTema.mp3']


def medir(pcm):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-', '-af',
                        'loudnorm=print_format=json', '-f', 'null', '-'], input=pcm, check=True, capture_output=True)
    return json.loads(re.findall(r'\{[^{}]*\}', r.stderr.decode())[-1])


def pcm_de(f, filtro):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-af', filtro, '-ar', '44100', '-ac', '2',
                           '-f', 'f32le', '-'], check=True, capture_output=True).stdout


salida = []
for nombre in NOMBRES:
    f = ORI / nombre
    antes = float(medir(pcm_de(f, 'anull'))['input_i'])
    g = OBJ - antes
    for _ in range(4):
        pcm = pcm_de(f, f'volume={g:.2f}dB,alimiter=limit={10 ** (TP / 20):.4f}:attack=5:release=60:level=disabled')
        m = medir(pcm)
        falta = OBJ - float(m['input_i'])
        if abs(falta) <= 0.3:
            break
        g += falta
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-',
                    '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libmp3lame',
                    '-b:a', '128k', '-id3v2_version', '0', '-write_xing', '0', str(OUT / nombre)],
                   input=pcm, check=True, capture_output=True)
    salida.append({'archivo': nombre, 'lufs_antes': antes, 'lufs': float(m['input_i']), 'pico': float(m['input_tp']),
                   'ganancia': round(g, 2)})
    print(json.dumps(salida[-1]))
(OUT / 'musica.json').write_text(json.dumps(salida, indent=1))
