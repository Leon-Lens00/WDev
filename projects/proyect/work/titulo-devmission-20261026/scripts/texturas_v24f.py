#!/usr/bin/env python3
"""v24f (25/11/2026): muestras circulares de los escenarios para la pantalla de escenario, como BossNereus
(texturas_boss.card): el icono BTN del juego (64 x 64, war3.mpq / War3x.mpq de 1.27b) ampliado a 256 y recortado a
su círculo con borde suave. Provisional hasta las capturas de cada escenario.
Uso: texturas_v24f.py BTN_DIR OUT_DIR  (BTN_DIR con BTNTempleOfTides.blp, BTNTownHall.blp, BTNHumanShipyard.blp)
"""
from pathlib import Path
import json, sys
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import texturas_heroe as th

ICONOS = [('EscCirculo0', 'BTNTempleOfTides'), ('EscCirculo1', 'BTNTownHall'), ('EscCirculo2', 'BTNHumanShipyard')]
N = 256
src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
rep = {}
for nombre, btn in ICONOS:
    # Sin el marco biselado del botón: 3 px de cada lado.
    im = Image.open(src / f'{btn}.blp').convert('RGB').crop((3, 3, 61, 61)).resize((N, N), Image.Resampling.LANCZOS)
    d = np.hypot(*np.mgrid[:N, :N] - (N - 1) / 2)
    alpha = np.clip(((N - 1) / 2 - d) / 3, 0, 1) * 255
    c = Image.fromarray(np.dstack([np.asarray(im), alpha]).round().astype(np.uint8), 'RGBA')
    c.save(out / f'{nombre}.png')
    rep[nombre] = th.blp(c, out / f'{nombre}.blp')
(out / 'v24f.json').write_text(json.dumps(rep, indent=1))
print('ok', sorted(rep))
