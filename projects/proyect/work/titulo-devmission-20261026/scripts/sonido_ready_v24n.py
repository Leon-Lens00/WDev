#!/usr/bin/env python3
"""v24n: voz READY de /home/snz/Música/ready.mp3 (Leon; sólo lectura).

El mp3 tiene 0,75 s de silencio y el sonido de 0,77 a 2,55 s. Se corta de 0,74 a 2,70 s (30 ms antes del golpe y
150 ms de cola), fundido de entrada de 5 ms y de salida de 60 ms. El mapa lo lanza a 1,9 s de la animación Birth
(letras ya dibujadas) y suelta la oleada a 3,75 s, al acabar la voz.
Salida: WAV 44100 Hz mono 16 bits, pico a -1 dB.
Uso: sonido_ready_v24n.py AUDIO_44100_MONO.wav SALIDA.wav
"""
import sys, wave
import numpy as np

w = wave.open(sys.argv[1]); sr = w.getframerate()
assert sr == 44100 and w.getnchannels() == 1
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.
# Comprobación del corte: silencio antes de 0,74 s y algo de sonido después.
assert np.max(np.abs(a[:int(0.70 * sr)])) < 0.02, np.max(np.abs(a[:int(0.70 * sr)]))
x = a[int(0.74 * sr):int(2.70 * sr)].copy()
fi, fo = int(0.005 * sr), int(0.06 * sr)
x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
x = x / np.max(np.abs(x)) * 10 ** (-1 / 20)
with wave.open(sys.argv[2], 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
    f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
on = np.argmax(np.abs(x) > 0.05) / sr
print(f'Ready.wav {len(x) / sr * 1000:.0f} ms, golpe a {on * 1000:.0f} ms')
