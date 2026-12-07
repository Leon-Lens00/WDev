#!/usr/bin/env python3
"""v29l (01/12/2026): modelos del Shinigami (fuentes/shinigami, sólo leído). Todas sus texturas son del juego.
- ShiShinigami.mdx: Hero_Shinigami.mdx de DevMission v0.96, tal cual.
- ShiSegador.mdx: Grim Reaper de Judash137 (copia de la Q, el Segador de la E y los de la R), tal cual.
- ShiGarra.mdx: Reaper's Claws Blue de DevMission v0.96, tal cual.
- ShiPrision.mdx, RetratoShinigami.mdx y MvpFrenteShinigami.mdx vienen hechos (prision_v29l.cjs, retrato_v29l.cjs,
  mvp_frente/mvp_limpio).
- HealthIconShinigami.mdx: HealthIconSoldado.mdx del mapa base con BTNBanshee del juego (campo fijo de 260 bytes).
Uso: modelos_v29l.py FUENTES GENERADOS BASE SALIDA
"""
from pathlib import Path
import sys

src, gen, base, out = map(Path, sys.argv[1:5])


def campo(b, viejo, nuevo, veces=1):
    pat = viejo.ljust(260, b'\0')
    assert b.count(pat) == veces, (viejo, b.count(pat))
    n = b.replace(pat, nuevo.ljust(260, b'\0'))
    assert len(n) == len(b)
    return n


hi = (base / 'HealthIconSoldado.mdx').read_bytes()
(out / 'HealthIconShinigami.mdx').write_bytes(
    campo(hi, b'war3mapImported\\BTNSoldado.blp', b'ReplaceableTextures\\CommandButtons\\BTNBanshee.blp'))
for s, d in [(src / 'Hero_Shinigami.mdx', 'ShiShinigami.mdx'), (src / 'GrimReaper.mdx', 'ShiSegador.mdx'),
             (src / "Reaper's Claws Blue.mdx", 'ShiGarra.mdx'), (gen / 'ShiPrision.mdx', 'ShiPrision.mdx'),
             (gen / 'RetratoShinigami.mdx', 'RetratoShinigami.mdx'),
             (gen / 'MvpFrenteShinigami.mdx', 'MvpFrenteShinigami.mdx')]:
    b = s.read_bytes()
    assert b'war3mapImported' not in b, d
    (out / d).write_bytes(b)
for f in sorted(out.iterdir()):
    print(f.name, f.stat().st_size)
