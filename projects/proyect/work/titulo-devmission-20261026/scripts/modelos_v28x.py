#!/usr/bin/env python3
"""v28x (01/12/2026): modelos del Soldado (celda 5) a partir de los de Toy Soldiers 1.56 (fuentes/v28x, copia de
puntos/toys156-terreno; SnaKy, Marine de qassamzed, torreta de Lord-T-Rex, explosiones de WILLTHEALMIGHTY).

Sólo se cambian rutas de textura en su campo fijo de 260 bytes (sin re-guardar):
- SldMarine.mdx (Marine.mdx) y RetratoSoldado.mdx (de retrato_soldado_v28x.cjs): US_Ranger.BLP → war3mapImported\\SldRanger.blp.
- HealthIconSoldado.mdx: HealthIconInvoker.mdx del mapa base con BTNSoldado.
- Efectos tal cual con nombre nuevo: SldNade, SldCohete (redrocket), SldMarca (aoe), SldTorreta (Turret), SldBala
  (Bullet), SldExpSuelo (EXground), SldExpSuelo2 (EXground2), SldExpAire (EXair), SldDestello (Flare), SldFogonazo
  (muzzleflash). Todas sus texturas están en los MPQ de 1.27b (comprobado); Rocket.mdx no se usa (pide HeroTinker.blp).
Uso: modelos_v28x.py FUENTES BASE RETRATO SALIDA   (BASE: HealthIconInvoker.mdx; RETRATO: RetratoSoldado.mdx generado)
"""
from pathlib import Path
import sys

src, base, ret, out = map(Path, sys.argv[1:5])
VIEJA, NUEVA = b'US_Ranger.BLP', b'war3mapImported\\SldRanger.blp'


def campo(b, viejo, nuevo, veces=1):
    pat = viejo.ljust(260, b'\0')
    assert b.count(pat) == veces, (viejo, b.count(pat))
    n = b.replace(pat, nuevo.ljust(260, b'\0'))
    assert len(n) == len(b)
    return n


for s, d in [(src / 'Marine.mdx', 'SldMarine.mdx'), (ret / 'RetratoSoldado.mdx', 'RetratoSoldado.mdx')]:
    (out / d).write_bytes(campo(s.read_bytes(), VIEJA, NUEVA))
(out / 'HealthIconSoldado.mdx').write_bytes(campo((base / 'HealthIconInvoker.mdx').read_bytes(),
                                                  b'war3mapImported\\BTNInvoker.blp', b'war3mapImported\\BTNSoldado.blp'))
for s, d in [('Nade.mdx', 'SldNade.mdx'), ('redrocket.mdx', 'SldCohete.mdx'), ('aoe.mdx', 'SldMarca.mdx'),
             ('Turret.mdx', 'SldTorreta.mdx'), ('Bullet.MDX', 'SldBala.mdx'), ('EXground.mdx', 'SldExpSuelo.mdx'),
             ('EXground2.mdx', 'SldExpSuelo2.mdx'), ('EXair.mdx', 'SldExpAire.mdx'), ('Flare.mdx', 'SldDestello.mdx'),
             ('muzzleflash.MDX', 'SldFogonazo.mdx')]:
    (out / d).write_bytes((src / s).read_bytes())
for f in sorted(out.iterdir()):
    print(f.name, f.stat().st_size)
