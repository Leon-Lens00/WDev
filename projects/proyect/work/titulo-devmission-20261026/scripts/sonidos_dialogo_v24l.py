#!/usr/bin/env python3
"""v24l: sonidos del panel de diálogo sacados del vídeo de Leon (recording_2026-11-25_14.46.37.mp4, sólo lectura).
Apertura: 0,68-1,70 s con fundidos. Escritura: bucle de 2,0 s (10 periodos de 0,2 s) desde 9,0 s, con fundido
cruzado de 15 ms para que el bucle no chasquee. Salida: WAV 22050 Hz mono 16 bits, pico a -3 dB.
Uso: sonidos_dialogo_v24l.py AUDIO_44100_MONO.wav DIR_SALIDA
"""
import sys, wave
import numpy as np
from pathlib import Path

w = wave.open(sys.argv[1]); sr = w.getframerate()
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.
out = Path(sys.argv[2])


def guardar(x, nombre):
    x = x / np.max(np.abs(x)) * 10 ** (-3 / 20)
    # 44100 -> 22050 con media de pares (filtro simple antes de diezmar).
    x = np.convolve(x, [0.25, 0.5, 0.25], 'same')[::2]
    with wave.open(str(out / nombre), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr // 2)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


x = a[int(0.68 * sr):int(1.70 * sr)].copy()
fi, fo = int(0.01 * sr), int(0.25 * sr)
x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
guardar(x, 'DialogoAbrir.wav')

n, c = int(2.0 * sr), int(0.015 * sr)
s0 = int(9.0 * sr)
x = a[s0:s0 + n].copy()
cola = a[s0 + n:s0 + n + c]
r = np.linspace(0, 1, c)
x[:c] = x[:c] * r + cola * (1 - r)   # el final real continúa en el principio
guardar(x, 'DialogoEscribir.wav')
print('ok', sorted(p.name for p in out.glob('*.wav')))
