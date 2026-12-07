#!/usr/bin/env python3
"""v29e (01/12/2026): modelos de Lob y Yetix a partir de Dev Us Dimensional v0.76a (fuentes/v29e, sólo leído) y del
pingüino nativo (War3x.mpq). Sólo se cambian rutas de textura en su campo fijo de 260 bytes (sin re-guardar):
- LobLobo.mdx (Lobo.mdx) y MvpFrenteLob.mdx: Lobo.blp (en la raíz del mapa original) → war3mapImported\\LobLobo.blp.
- YtxLluvia.mdx (FrostBoltRainV) y YtxRayo.mdx (FrostBoltV1): sus 8 texturas war3mapImported\\X.blp →
  war3mapImported\\YtxX.blp (el mapa ya trae un war3mapImported\\dust3.blp distinto).
- HealthIconLob / HealthIconYetix: HealthIconSoldado.mdx del mapa base con BTNDireWolf / BTNPenguin del juego.
- Tal cual con nombre nuevo: LobGarra (Reaper's Claws Red), YtxHielo (Ice Shard); YtxPinguino, RetratoLob,
  RetratoYetix y MvpFrenteYetix vienen ya hechos (hornear_escala_v29e.cjs, retrato_v29e.cjs, mvp_frente/mvp_limpio).
No se usan Winter Blast SD ni Crystal Beartrap SD: piden texturas de Reforged (_hd.w3mod:) que 1.27b no tiene.
Uso: modelos_v29e.py FUENTES GENERADOS BASE SALIDA
"""
from pathlib import Path
import sys

src, gen, base, out = map(Path, sys.argv[1:5])
YTX = ['MidnightGlow', 'flaresimple_bw', 'dust3', 'ChillGlow', 'shockwavewarp01_bw', 'AzureTail4Faded', 'ChillStar',
       'flarecross_bw']


def campo(b, viejo, nuevo, veces=1):
    pat = viejo.ljust(260, b'\0')
    assert b.count(pat) == veces, (viejo, b.count(pat))
    n = b.replace(pat, nuevo.ljust(260, b'\0'))
    assert len(n) == len(b)
    return n


LOBO = (b'Lobo.blp', b'war3mapImported\\LobLobo.blp')
(out / 'LobLobo.mdx').write_bytes(campo((src / 'Lobo.mdx').read_bytes(), *LOBO))
(out / 'MvpFrenteLob.mdx').write_bytes(campo((gen / 'MvpFrenteLob.mdx').read_bytes(), *LOBO))
for s, d in [('FrostBoltRainV.mdx', 'YtxLluvia.mdx'), ('FrostBoltV1.mdx', 'YtxRayo.mdx')]:
    b = (src / s).read_bytes()
    for t in YTX:
        v = ('war3mapImported\\' + t + '.blp').encode()
        if v.ljust(260, b'\0') in b:
            b = campo(b, v, ('war3mapImported\\Ytx' + t + '.blp').encode())
    assert b'war3mapImported\\' not in b.replace(b'war3mapImported\\Ytx', b''), d
    (out / d).write_bytes(b)
hi = (base / 'HealthIconSoldado.mdx').read_bytes()
for d, t in [('HealthIconLob.mdx', b'BTNDireWolf.blp'), ('HealthIconYetix.mdx', b'BTNPenguin.blp')]:
    (out / d).write_bytes(campo(hi, b'war3mapImported\\BTNSoldado.blp', b'ReplaceableTextures\\CommandButtons\\' + t))
for s, d in [(src / 'ReapersClawsRed.mdx', 'LobGarra.mdx'), (src / 'IceShard.mdx', 'YtxHielo.mdx'),
             (gen / 'YtxPinguino.mdx', 'YtxPinguino.mdx'), (gen / 'RetratoLob.mdx', 'RetratoLob.mdx'),
             (gen / 'RetratoYetix.mdx', 'RetratoYetix.mdx'), (gen / 'MvpFrenteYetix.mdx', 'MvpFrenteYetix.mdx')]:
    (out / d).write_bytes(s.read_bytes())
for f in sorted(out.iterdir()):
    print(f.name, f.stat().st_size)
