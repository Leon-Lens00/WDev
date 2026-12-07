#!/usr/bin/env python3
"""v32v (06/12/2026): archivos de los brasileños de la Ciudad (Leon: la Ciudad pasa a peruanos + brasileños; Negro
Cabeza y Brazilian como jefes 8 y 9; sus voces al matar).

Fuentes, sólo lectura (extraídas con «wc3ctl mpq extract-all», bloques sin nombre resueltos con name-recover):
- «Attack of the Brazilians» (sha256 6e21fe69…): bloque 18 war3mapImported\\Fetish.mdx, 19 Fetish.blp (azul, 128 px),
  20 BTNFetish.blp, 21 DISBTNFetish.blp, 26 war3mapImported\\TrollShaman.mdx (Renegado), 25 Textures\\TrollShaman.blp
  (256 px); voces 31, 32, 38 y 39 (41, 42, 40 y 43 son copias).
- pattack130 (~/Descargas): bloque 54 FetishANIM4 (Negro Cabeza) con su textura 92 (256 px). Las dos versiones piden
  «Fetish.blp»: la de pattack pasa a pedir «FetishNegro.blp» (mismo campo de 260 bytes) y se guarda como
  FetishNegro.mdx.
Voces: mono 22050 Hz, MP3 32 kbps, nivel medio (volumedetect) llevado a -13 dB, la mediana de las PeruVoz del mapa.
Uso: brasil_v32v.py DIR_BRASIL_UNNAMED DIR_PATTACK_UNNAMED SALIDA
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

BRA, PAT, OUT = (Path(a) for a in sys.argv[1:4])
OUT.mkdir(parents=True, exist_ok=True)
NIVEL = -13.0
COPIAS = {18: 'Fetish.mdx', 19: 'Fetish.blp', 20: 'BTNFetish.blp', 21: 'DISBTNFetish.blp', 26: 'TrollShaman.mdx',
          25: 'TrollShaman.blp'}
for b, n in COPIAS.items():
    (OUT / n).write_bytes((BRA / f'block_{b}{Path(n).suffix}').read_bytes())

m = (PAT / 'block_54.mdx').read_bytes()
v = b'Fetish.blp'
assert m.count(v) == 1
i = m.index(v)
assert m[i + len(v):i + 260] == bytes(260 - len(v)), 'campo de textura inesperado'
n = b'FetishNegro.blp'
(OUT / 'FetishNegro.mdx').write_bytes(m[:i] + n.ljust(260, b'\0') + m[i + 260:])
(OUT / 'FetishNegro.blp').write_bytes((PAT / 'block_92.blp').read_bytes())


def media(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True, check=True)
    return float(re.search(r'mean_volume: (-?[\d.]+) dB', r.stderr).group(1))


for k, b in enumerate((31, 32, 38, 39), 1):
    f = BRA / f'block_{b}.wav'
    g = NIVEL - media(f)
    o = OUT / f'BraVoz{k}.mp3'
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(f), '-af', f'volume={g:.2f}dB',
                    '-ac', '1', '-ar', '22050', '-c:a', 'libmp3lame', '-b:a', '32k', '-map_metadata', '-1',
                    '-fflags', '+bitexact', '-flags:a', '+bitexact', str(o)], check=True)
    d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(o)],
                       capture_output=True, text=True, check=True).stdout.strip()
    print(f'BraVoz{k}.mp3 bloque {b} ganancia {g:+.2f} dB duración {float(d):.2f} s nivel {media(o):.1f} dB')
for f in sorted(OUT.iterdir()):
    if f.name != 'SHA256SUMS':
        print(hashlib.sha256(f.read_bytes()).hexdigest()[:12], f.stat().st_size, f.name)
