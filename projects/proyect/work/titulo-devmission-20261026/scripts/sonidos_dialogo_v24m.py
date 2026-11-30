#!/usr/bin/env python3
"""v24m: sonidos del panel de diálogo sacados del vídeo nuevo de Leon (recording_2026-11-25_15.30.52.mp4, sólo
lectura; "no tiene sonido de fondo y está mejor"). Audio: ffmpeg -i VIDEO -vn -ac 1 -ar 44100 -c:a pcm_s16le.

- Apertura: 0,645-1,25 s (golpe a 0,655 s), fundido de entrada de 5 ms y de salida de 150 ms.
- Escritura: el tecleo del vídeo se repite exacto cada 400 ms (correlación 0,999 a 17640 muestras, medido en los
  tramos de 4,66 s y 6,52 s): bucle de un ciclo desde 4,66 s, con fundido cruzado de 15 ms con su continuación.
Salida: WAV 22050 Hz mono 16 bits, pico a -3 dB (como v24l).
Uso: sonidos_dialogo_v24m.py AUDIO_44100_MONO.wav DIR_SALIDA
"""
import sys, wave
import numpy as np
from pathlib import Path

w = wave.open(sys.argv[1]); sr = w.getframerate()
assert sr == 44100 and w.getnchannels() == 1
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.
out = Path(sys.argv[2])


def guardar(x, nombre):
    x = x / np.max(np.abs(x)) * 10 ** (-3 / 20)
    # 44100 -> 22050 con media de pares (filtro simple antes de diezmar).
    x = np.convolve(x, [0.25, 0.5, 0.25], 'same')[::2]
    with wave.open(str(out / nombre), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr // 2)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    print(nombre, f'{len(x) / (sr // 2) * 1000:.0f} ms')


x = a[int(0.645 * sr):int(1.25 * sr)].copy()
fi, fo = int(0.005 * sr), int(0.15 * sr)
x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
guardar(x, 'DialogoAbrir.wav')

n, c = 17640, int(0.015 * sr)
s0 = int(4.66 * sr)
x = a[s0:s0 + n].copy()
cola = a[s0 + n:s0 + n + c]
r = np.linspace(0, 1, c)
x[:c] = x[:c] * r + cola * (1 - r)   # el final real continúa en el principio
guardar(x, 'DialogoEscribir.wav')
