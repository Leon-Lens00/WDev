#!/usr/bin/env python3
"""v23l (24/11/2026): voces de los peruchos más fuertes (Leon tras v23k: "hace falta subir mas el volumen de los audios").

Leon: "/home/snz/Descargas/Audio de peruchos recorta los silencios y aumenta el volumen de los sonidos muy bajos para
que estén nivelados todos y las agregaras al juego, sonaran en aleatorio al matar una unidad wave, sin interponerse uno
entre otros".

Por cada nota de voz (fuentes/peruchos, copia de la carpeta de Leon con SHA256SUMS):
- Se decodifica a 48 kHz mono; los audios con la misma señal (duplicados) entran una sola vez.
- Silencios: se quita el del principio y el del final (ventanas de 20 ms por debajo de max(pico − 35 dB, −55 dBFS),
  con 60 ms de margen) y los huecos interiores de más de 0,6 s se acortan a 0,3 s (con fundido de 10 ms).
- Volumen: sonoridad integrada igual para todos (EBU R128 medida con ffmpeg loudnorm): ganancia hasta −11 LUFS (v23l; −16 en v23k) y
  limitador de picos a −1 dB, así los bajos suben y los fuertes bajan.
- MP3 mono 44,1 kHz 96 kbps (como RDK_RompeRacha.mp3, que ya suena en el mapa con CreateSound 2D).
Salida: PeruVoz01..NN.mp3 y peruchos.json (archivo, origen, duración en s, sonoridad antes y después).
Uso: peruchos_v23k.py DIR_ORIGEN DIR_SALIDA   (python con numpy; ffmpeg en el PATH)
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ORI, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
VEN = SR // 50                 # 20 ms
OBJ_LUFS, OBJ_TP = -11., -1.0  # v23l: antes -16 y -1,5


def decodifica(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       check=True, capture_output=True)
    return np.frombuffer(r.stdout, '<f4').copy()


def sonoridad(x):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                        f'loudnorm=I={OBJ_LUFS}:TP={OBJ_TP}:LRA=11:print_format=json', '-f', 'null', '-'],
                       input=x.astype('<f4').tobytes(), check=True, capture_output=True)
    return json.loads(re.findall(r'\{[^{}]*\}', r.stderr.decode())[-1])


def recorta(x):
    n = len(x) // VEN
    rms = np.sqrt((x[:n * VEN].reshape(n, VEN) ** 2).mean(1) + 1e-12)
    umbral = max(rms.max() * 10 ** (-35 / 20), 10 ** (-55 / 20))
    voz = rms >= umbral
    idx = np.flatnonzero(voz)
    assert len(idx), 'sin voz'
    margen = 3                   # 60 ms
    a, b = max(0, idx[0] - margen), min(n, idx[-1] + 1 + margen)
    partes, i = [], a
    fundido = np.linspace(0, 1, SR // 100)
    while i < b:
        j = i
        while j < b and voz[j] == voz[i]:
            j += 1
        tramo = x[i * VEN:j * VEN]
        if not voz[i] and i > a and j < b and (j - i) * VEN > 0.6 * SR:
            m = int(0.15 * SR)
            baja, sube = tramo[:m].copy(), tramo[-m:].copy()
            baja[-len(fundido):] *= fundido[::-1]
            sube[:len(fundido)] *= fundido
            tramo = np.concatenate([baja, sube])
        partes.append(tramo)
        i = j
    y = np.concatenate(partes)
    f = SR // 100
    y[:f] *= fundido
    y[-f:] *= fundido[::-1]
    return y


vistos, salida = {}, []
for p in sorted(ORI.iterdir()):
    if p.suffix.lower() not in ('.ogg', '.opus'):
        continue
    x = decodifica(p)
    h = hashlib.sha256(np.round(x * 32767).astype('<i2').tobytes()).hexdigest()
    if h in vistos:
        print('duplicado:', p.name, '=', vistos[h])
        continue
    vistos[h] = p.name
    y = recorta(x)
    antes = sonoridad(x)
    m = sonoridad(y)
    n = len(salida) + 1
    nombre = f'PeruVoz{n:02d}.mp3'
    # Ganancia fija hasta la sonoridad objetivo y limitador de picos (loudnorm sólo es lineal si cabe el pico, y en
    # los audios cortos su modo dinámico dejaba algunos más bajos).
    # El limitador resta sonoridad a los que suben mucho: hasta 4 pasadas sumando lo que falta.
    g = OBJ_LUFS - float(m['input_i'])
    for _ in range(4):
        filtro = f'volume={g:.2f}dB,alimiter=limit={10 ** (OBJ_TP / 20):.4f}:attack=5:release=60:level=disabled'
        wav = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                              filtro, '-ar', '44100', '-ac', '1', '-f', 'f32le', '-'],
                             input=y.astype('<f4').tobytes(), check=True, capture_output=True).stdout
        z = np.frombuffer(wav, '<f4')
        despues = sonoridad(np.interp(np.arange(0, len(z) * SR / 44100) * 44100 / SR, np.arange(len(z)), z))
        falta = OBJ_LUFS - float(despues['input_i'])
        if abs(falta) <= 0.5:
            break
        g += falta
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', '-',
                    '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libmp3lame',
                    '-b:a', '96k', '-id3v2_version', '0', '-write_xing', '0', str(OUT / nombre)],
                   input=wav, check=True, capture_output=True)
    salida.append({'archivo': nombre, 'origen': p.name, 'antes_s': round(len(x) / SR, 2),
                   'dur': round(len(z) / 44100, 2), 'lufs_antes': float(antes['input_i']),
                   'lufs': float(despues['input_i']), 'pico': float(despues['input_tp']), 'ganancia': round(g, 2)})
    print(json.dumps(salida[-1], ensure_ascii=False))
(OUT / 'peruchos.json').write_text(json.dumps(salida, indent=1, ensure_ascii=False))
print(len(salida), 'voces;', round(sum(s['antes_s'] for s in salida), 1), 's ->', round(sum(s['dur'] for s in salida), 1), 's')
