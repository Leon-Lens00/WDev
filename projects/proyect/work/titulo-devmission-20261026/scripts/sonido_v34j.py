#!/usr/bin/env python3
"""v34j (08/12/2026): MenAparece.wav, el sonido de cada aparición del menú de escenarios, recortado del vídeo de Leon
(recording_2026-12-08_00.31.53.mp4, sólo lectura): mono 22050 Hz 16 bits, de 0,968 a 1,052 s (un golpe entero entre
dos: suenan cada 0,0825 s desde 0,555 s), con 3 ms de entrada, 9 ms de salida y pico a 0,7.
Uso: sonido_v34j.py VIDEO SALIDA_WAV
"""
import subprocess, sys, wave
import numpy as np

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vn', '-ac', '1', '-ar', '22050', '-f', 's16le',
                      '-acodec', 'pcm_s16le', '-'], check=True, capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float64)
sr = 22050
s = x[int(0.968 * sr):int(1.052 * sr)].copy()
f = int(0.003 * sr)
s[:f] *= np.linspace(0, 1, f)
s[-3 * f:] *= np.linspace(1, 0, 3 * f)
s *= 0.7 * 32767 / np.abs(s).max()
o = wave.open(sys.argv[2], 'wb')
o.setnchannels(1)
o.setsampwidth(2)
o.setframerate(sr)
o.writeframes(np.round(s).astype(np.int16).tobytes())
o.close()
print('MenAparece.wav: %d muestras (%.3f s)' % (len(s), len(s) / sr))
