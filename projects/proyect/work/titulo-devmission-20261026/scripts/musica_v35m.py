#!/usr/bin/env python3
"""v35m (09/12/2026): Leon: «agregamos estas nuevas pistas a cambio de las otras, las de MMX Regenesis 1.03.0 - OST,
uno por mapa». Un tema fijo por escenario: OleadaTema(e+1).mp3 para el escenario e (0-13). Sustituye OleadaTema1-10 y
añade 11-14 (los 11-17 antiguos ya no estaban en el mapa).
Mismo método que musica_v27u.py: MP3 estéreo de 64 kbps, 44,1 kHz, mediana de energía en ventanas de 3 s a −9,3 dB,
limitador a −2 dB, sin metadatos. Las fuentes (OGG, que 1.27b no reproduce) no se tocan.
Uso: musica_v35m.py DIR_SALIDA   (ffmpeg en el PATH)
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SRC = Path('/home/snz/Descargas/MMX Regenesis 1.03.0 - OST')
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
TP, OBJ = -2.0, -9.3
# escenario: (nombre, pista)
TEMAS = [('Swamped Temple', 'Swamp.ogg'), ('La Ciudad', 'IntroLevelSong.ogg'), ('Gold Port', 'Train.ogg'),
         ('Village Protectors', 'FireSong.ogg'), ('Base Militar', 'SigmaFortress2.ogg'), ('Campo de Yetix', 'Snow.ogg'),
         ('Costa del Caribe', 'Water.ogg'), ('Arena de Grom', 'DesertSong.ogg'), ('Templo Zandalari', 'GBD.ogg'),
         ('Bosque del Anciano', 'Air.ogg'), ('Santuario Pandaren', 'SigmaFortress3.ogg'), ('Overcraft', 'Space.ogg'),
         ('Altar de Terrallende', 'SigmaWolf.ogg'), ('Torre AAA', 'SigmaFortress1.ogg')]


def pcm_de(f, filtro):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-af', filtro, '-ar', '44100', '-ac', '2',
                           '-f', 'f32le', '-'], check=True, capture_output=True).stdout


def rms(pcm):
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
for e, (esc, pista) in enumerate(TEMAS):
    f = SRC / pista
    antes = rms(pcm_de(f, 'anull'))[0]
    g = OBJ - antes
    dst = OUT / f'OleadaTema{e + 1}.mp3'
    for _ in range(6):
        pcm = pcm_de(f, f'volume={g:.2f}dB,alimiter=limit={10 ** (TP / 20):.4f}:attack=5:release=60:level=disabled')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-',
                        '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', '64k', str(dst)], input=pcm, check=True)
        final = rms(pcm_de(dst, 'anull'))
        if abs(OBJ - final[0]) <= 0.15:
            break
        g += OBJ - final[0]
    else:
        sys.exit(f'{pista}: no llega a {OBJ} ({final[0]})')
    d0, d1 = duracion(f), duracion(dst)
    assert abs(d0 - d1) < 0.1, (pista, d0, d1)
    salida.append({'escenario': e, 'nombre': esc, 'pista': pista, 'archivo': dst.name, 'rms_antes': round(antes, 2),
                   'rms': round(final[0], 2), 'pico': round(final[1], 2), 'ganancia': round(g, 2),
                   'bytes': [f.stat().st_size, dst.stat().st_size], 'duracion': round(d1, 2)})
    print(f'{e:2d} {esc:22s} {pista:20s} {antes:6.1f} -> {final[0]:.1f} dB, pico {final[1]:.1f}, '
          f'{f.stat().st_size // 1024} -> {dst.stat().st_size // 1024} KB, {d1:.0f} s')
(OUT / 'musica.json').write_text(json.dumps(salida, indent=1, ensure_ascii=False) + '\n')
print('total', sum(x['bytes'][1] for x in salida) // 1024, 'KB')
