#!/usr/bin/env python3
"""v28y (01/12/2026): modelos del mortero del Machinegunner y del humo de Toy Soldiers 1.56 (fuentes/v28y, copia de
puntos/toys156-terreno; SnaKy).

- SldMortero.mdx (Model\\rocket.mdx): su cuerpo pide Textures\\HeroTinker.blp, que no está ni en Toys ni en 1.27b; se
  cambia en su campo fijo de 260 bytes por Textures\\white.blp (war3.mpq), así se ve blanco como en Toys sin pedir
  un archivo que falta. El resto de texturas está en los MPQ de 1.27b (comprobado).
- SldEstela.mdx (Model\\bluerocket.mdx, la estela blanca que Toys pega al cohete con AId8) y SldHumo.mdx
  (Model\\Smoke.mdx), tal cual.
Uso: modelos_v28y.py FUENTES SALIDA
"""
from pathlib import Path
import sys

src, out = map(Path, sys.argv[1:3])
b = (src / 'rocket.mdx').read_bytes()
pat = b'Textures\\HeroTinker.blp'.ljust(260, b'\0')
assert b.count(pat) == 1
n = b.replace(pat, b'Textures\\white.blp'.ljust(260, b'\0'))
assert len(n) == len(b)
(out / 'SldMortero.mdx').write_bytes(n)
(out / 'SldEstela.mdx').write_bytes((src / 'bluerocket.mdx').read_bytes())
(out / 'SldHumo.mdx').write_bytes((src / 'Smoke.mdx').read_bytes())
for f in sorted(out.glob('Sld*.mdx')):
    print(f.name, f.stat().st_size)
