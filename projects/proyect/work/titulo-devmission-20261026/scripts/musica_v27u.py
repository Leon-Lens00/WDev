#!/usr/bin/env python3
"""v27u (30/11/2026): toda la música a MP3 estéreo de 64 kbps, con el mismo nivel en todos los temas.

Leon: "aplica las musicas de 64" (tras oír las muestras de /home/snz/Documentos/Musicx) y "dentro del juego ajustas el
volumen ya que hay tema que por defecto suena bajo".
Medido en v27t (ffmpeg volumedetect, energía media de todo el archivo, el criterio de v27n): OleadaTema1-17 y
DialogoTema entre −11,8 y −12,9 dB; IntroCancion y PresTema −13,5 (1 dB menos a propósito, v27n: suenan con el
grupo de música / volumen 127 en lugar de 113).
Leon después: "en las musicas hay que ver el promedio del sonido, ya que a veces son picos breves y mayoria suena poco".
Por eso el nivel ya no es la energía media de todo el archivo (la suben los tramos fuertes) sino la MEDIANA de la
energía en ventanas de 3 s: lo que suena la mayor parte del tiempo. Medido en v27t: temas de −8,6 (13) a −9,7 (4);
IntroCancion −10,3 y PresTema −10,2.
Cada tema se recodifica desde el del mapa con la ganancia que deja esa mediana en su objetivo (±0,15 dB medido sobre el
MP3 final): −9,3 dB los temas de oleada y diálogo (casi la mediana de todos, −9,2; el 17 no pasa de −9,4 sin aplastarlo); −10,3 IntroCancion y PresTema (1 dB menos,
como en v27n). Limitador de picos a
−2 dB (a 64 kbps el MP3 decodificado sube hasta 1 dB sobre lo limitado), 44,1 kHz, sin metadatos.
Uso: musica_v27u.py DIR_IMPORTS_MAPA DIR_SALIDA   (ffmpeg en el PATH)
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

MAPA, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
TP = -2.0
PISTAS = [(f'OleadaTema{i}.mp3', -9.3) for i in range(1, 18)] + [('DialogoTema.mp3', -9.3),
                                                                  ('IntroCancion.mp3', -10.3), ('PresTema.mp3', -10.3)]


def pcm_de(f, filtro):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-af', filtro, '-ar', '44100', '-ac', '2',
                           '-f', 'f32le', '-'], check=True, capture_output=True).stdout


def rms(pcm):
    """(mediana de ventanas de 3 s, pico) en dB; la energía de una ventana es la media de L² y R² (+3 dB)."""
    x = np.frombuffer(pcm, np.float32).reshape(-1, 2)
    e = (x.astype(np.float64) ** 2).mean(1)
    w = 44100 * 3
    n = max(1, len(e) // w)
    v = 10 * np.log10(e[:n * w].reshape(n, w).mean(1) + 1e-12) + 3.01
    return float(np.median(v)), float(20 * np.log10(np.abs(x).max() + 1e-12))


def duracion(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                 str(f)], check=True, capture_output=True, text=True).stdout)


salida = []
for nombre, obj in PISTAS:
    f = MAPA / nombre
    antes = rms(pcm_de(f, 'anull'))[0]
    g = obj - antes
    dst = OUT / nombre
    for _ in range(6):
        pcm = pcm_de(f, f'volume={g:.2f}dB,alimiter=limit={10 ** (TP / 20):.4f}:attack=5:release=60:level=disabled')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-',
                        '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', '64k', str(dst)], input=pcm, check=True)
        final = rms(pcm_de(dst, 'anull'))
        if abs(obj - final[0]) <= 0.15:
            break
        g += obj - final[0]
    else:
        sys.exit(f'{nombre}: no llega a {obj} ({final[0]})')
    d0, d1 = duracion(f), duracion(dst)
    assert abs(d0 - d1) < 0.1, (nombre, d0, d1)
    salida.append({'archivo': nombre, 'rms_antes': antes, 'rms': final[0], 'pico': final[1], 'ganancia': round(g, 2),
                   'bytes': [f.stat().st_size, dst.stat().st_size], 'duracion': [round(d0, 2), round(d1, 2)]})
    print(f'{nombre}: {antes:.1f} -> {final[0]:.1f} dB (ganancia {g:.2f}, pico {final[1]:.1f}), '
          f'{f.stat().st_size // 1024} -> {dst.stat().st_size // 1024} KB')
(OUT / 'musica.json').write_text(json.dumps(salida, indent=1, ensure_ascii=False) + '\n')
