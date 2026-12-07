#!/usr/bin/env python3
"""v32w (06/12/2026): archivos de la raza de la Torre AAA (memes de Dark Citadel y unidades de la Torre AAA).

Leon: «completa todo ello» (v32w, plan devmission-viaje-v32u.md «v32w»: comunes y élites de memes y de AAA, un minijefe
por tramo con su voz de entrada y de muerte, Cuy Mágico y Sideral en los dos últimos).
Fuentes, sólo lectura (extraídas con «wc3ctl mpq extract-all»; los bloques sin nombre de Dark Citadel resueltos con
name-recover y los nombres de su war3map.j):
- TD Dark Citadel v1.6d (sha256 ccbf9bd5…), carpeta DC = _unnamed: modelos por bloque (MODELOS) con su textura de la
  raíz (TEXTURAS); voces WTFMiniboss (VOCES).
- Torre - AAA!v1.9fL (sha256 8de54ace…), carpeta AAA con nombres: Cuy Mágico, cocodrilo, incinerador, ogro, su icono y
  la voz del cuy.
- unidades-v32v (optimizar-unidades-v32v.sh): leopardo y Sideral bebasaurio ya optimizados.
Texturas: JPEG 85 (blp_jpeg.py) desde el mipmap que deja el lado en ≤ 256 (comunes) o ≤ 512 (jefes); los TGA pasan a
BLP y su nombre en el MDX cambia en el mismo campo de 260 bytes.
Voces: mono 22050 Hz, MP3 32 kbps, nivel medio -13 dB (como BraVoz), como mucho 15 s con fundido final de 1,5 s.
Uso: memes_v32w.py DC AAA UNIDADES_V32V SALIDA     (luego optimizar los MDX con soldar.cjs / write.cjs)
"""
import hashlib
import io
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blp_jpeg
from PIL import Image

DC, AAA, V32V, OUT = (Path(a) for a in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)
NODE = '/home/snz/Documentos/Slendytubbies-WC3-recuperado-2026-10-09/runtime-linux/node-v22.14.0-linux-x64/bin/node'
RGBA = Path(__file__).resolve().parent / 'blp_rgba.cjs'
TMP = OUT / '_tmp'
TMP.mkdir(exist_ok=True)

# Modelo de salida: (origen, {textura vieja: nueva}).
MODELOS = {
    'Manifestante.mdx': (DC / 'block_342.mdx', {}),
    'PoliciaPNP.mdx': (DC / 'block_339.mdx', {}),
    'TioQuispe.mdx': (DC / 'block_478.mdx', {'MamaniQuispe_HD.tga': 'MamaniQuispe.blp'}),
    'Sicario.mdx': (DC / 'block_211.mdx', {'Chorro.tga': 'Chorro.blp'}),
    'Paillan.mdx': (DC / 'block_220.mdx', {'Meme.tga': 'MemePaillan.blp'}),
    'Trollface.mdx': (DC / 'block_230.mdx', {}),
    'Macaco.mdx': (DC / 'block_253.mdx', {}),
    'Faraon.mdx': (DC / 'block_256.mdx', {}),
    'ElTurry.mdx': (DC / 'block_404.mdx', {}),
    'Susana.mdx': (DC / 'block_408.mdx', {}),
    'SideralH.mdx': (DC / 'block_303.mdx', {}),
    'PioChicken.mdx': (DC / 'block_338.mdx', {}),
    'Gahela.mdx': (DC / 'block_259.mdx', {}),
    'Chupetin.mdx': (DC / 'block_310.mdx', {}),
    'PedroCastillo.mdx': (DC / 'block_261.mdx', {}),
    'AnibalTorres.mdx': (DC / 'block_343.mdx', {}),
    'Moneda.mdx': (DC / 'block_104.mdx', {}),
    'SideralX2.mdx': (V32V / 'SideralX2.mdx', {}),
    'FootBallLeopardX_opt.mdx': (V32V / 'FootBallLeopardX_opt.mdx', {}),
    'CuyMagico.mdx': (AAA / 'Modelo Cuy Magico' / 'CuymagicoXX.mdx', {}),
    'Cocodrilo.mdx': (AAA / 'Modelo Cocodrilo X' / 'MaestroCocodriloX_opt.mdx', {}),
    'GoblinIncinerator.mdx': (AAA / 'war3mapImported' / 'GoblinIncinerator.mdx', {}),
    'FrikiOgre.mdx': (AAA / 'war3mapImported' / 'FrikiOgre.mdx', {}),
}
# Textura de la raíz: (origen, lado máximo).
TEXTURAS = {
    'ManifestanteTexture.blp': (DC / 'block_341.blp', 256),
    'InfPNPTexture.blp': (DC / 'block_340.blp', 256),
    'MamaniQuispe.blp': (DC / 'block_479.bin', 256),
    'Chorro.blp': (DC / 'block_212.bin', 256),
    'MemePaillan.blp': (DC / 'block_226.bin', 256),
    'AvatarOfTrollface.blp': (DC / 'block_229.blp', 256),
    'NeoGorilla.blp': (DC / 'block_255.blp', 256),
    'FaraonLST.blp': (DC / 'block_257.blp', 512),
    'ElTurryTexture.blp': (DC / 'block_336.blp', 512),
    'Elektra.blp': (DC / 'block_407.blp', 512),
    'SideralHTexture.blp': (DC / 'block_304.blp', 512),
    'PioChikenTexture.blp': (DC / 'block_337.blp', 512),
    'Gaelatron.blp': (DC / 'block_258.blp', 512),
    'ChupetinTexture.blp': (DC / 'block_309.blp', 512),
    'PCTF.blp': (DC / 'block_260.blp', 512),
    'CanibalTorresTexture.blp': (DC / 'block_344.blp', 256),
    'SideralTexture.blp': (DC / 'block_302.blp', 512),
    'FootBallLeopard.blp': (AAA / 'FootBallLeopard.blp', 256),
    'CuyMagico.blp': (AAA / 'CuyMagico.blp', 512),
}
ICONOS = {'BTNCuyBCPIcon.blp': AAA / 'ReplaceableTextures' / 'CommandButtons' / 'BTNCuyBCPIcon.blp'}
# Voces: nombre de salida → origen. E = entrada, M = muerte; número = jefe k de la Torre (Sideral comparte las suyas).
VOCES = {
    'TorreVozE0.mp3': DC / 'block_289.mp3', 'TorreVozM0.mp3': DC / 'block_296.mp3',   # Pedro Castillo
    'TorreVozE1.mp3': DC / 'block_290.mp3', 'TorreVozM1.mp3': DC / 'block_295.mp3',   # Gahela
    'TorreVozE2.mp3': DC / 'block_312.mp3', 'TorreVozM2.mp3': DC / 'block_311.mp3',   # Chupetín
    'TorreVozE3.mp3': DC / 'block_291.mp3', 'TorreVozM3.mp3': DC / 'block_293.mp3',   # Faraón
    'TorreVozE4.mp3': DC / 'block_375.mp3', 'TorreVozM4.mp3': DC / 'block_380.mp3',   # El Turry
    'TorreVozE5.mp3': DC / 'block_379.mp3', 'TorreVozM5.mp3': DC / 'block_378.mp3',   # Pio Chicken
    'TorreVozE6.mp3': DC / 'block_409.mp3', 'TorreVozM6.mp3': DC / 'block_410.mp3',   # Susana
    'TorreVozE7.mp3': DC / 'block_305.mp3', 'TorreVozM7.mp3': DC / 'block_306.mp3',   # Sideral (humano y bebasaurio)
    'TorreVozE9.mp3': AAA / 'Musica' / 'CuyLineaVoz.mp3',                            # Cuy Mágico
    'TorreVozMA.mp3': DC / 'block_376.mp3',                                           # Aníbal Torres (élite)
}
NIVEL, MAX_S, FUNDIDO = -13.0, 15.0, 1.5


def textura(origen, lado):
    b = origen.read_bytes()
    if b[:4] == b'BLP1':
        w = int.from_bytes(b[12:16], 'little')
        mip = 0
        while w >> mip > lado:
            mip += 1
        r = subprocess.run([NODE, str(RGBA), str(origen), str(mip), str(TMP / 't.rgba')], capture_output=True,
                           text=True, check=True)
        s = re.search(r'"w":(\d+),"h":(\d+)', r.stdout)
        im = Image.frombytes('RGBA', (int(s[1]), int(s[2])), (TMP / 't.rgba').read_bytes())
    else:
        im = Image.open(io.BytesIO(b))
        im.load()
        im = im.convert('RGBA')
        while im.size[0] > lado:
            im = im.resize((im.size[0] // 2, im.size[1] // 2), Image.BOX)
    assert im.size[0] == im.size[1] and im.size[0] & (im.size[0] - 1) == 0 and im.size[0] <= lado, im.size
    return blp_jpeg.blp_jpeg(im, 85)


def renombra(m, cambios):
    for v, n in cambios.items():
        v, n = v.encode(), n.encode()
        assert m.count(v) == 1, v
        i = m.index(v)
        assert m[i + len(v):i + 260] == bytes(260 - len(v)), v
        m = m[:i] + n.ljust(260, b'\0') + m[i + 260:]
    return m


def media(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True, check=True)
    return float(re.search(r'mean_volume: (-?[\d.]+) dB', r.stderr).group(1))


def duracion(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                 str(f)], capture_output=True, text=True, check=True).stdout.strip())


for n, (o, c) in MODELOS.items():
    (OUT / n).write_bytes(renombra(o.read_bytes(), c))
for n, (o, lado) in TEXTURAS.items():
    (OUT / n).write_bytes(textura(o, lado))
for n, o in ICONOS.items():
    (OUT / n).write_bytes(o.read_bytes())
for n, o in VOCES.items():
    g = NIVEL - media(o)
    d = min(MAX_S, duracion(o))
    af = f'volume={g:.2f}dB'
    if duracion(o) > MAX_S:
        af += f',afade=t=out:st={MAX_S - FUNDIDO}:d={FUNDIDO}'
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(o), '-t', str(d), '-af', af,
                    '-ac', '1', '-ar', '22050', '-c:a', 'libmp3lame', '-b:a', '32k', '-map_metadata', '-1',
                    '-fflags', '+bitexact', '-flags:a', '+bitexact', str(OUT / n)], check=True)
    print(f'{n} ganancia {g:+.2f} dB duración {duracion(OUT / n):.2f} s')
for f in sorted(TMP.iterdir()):
    f.unlink()
TMP.rmdir()
for f in sorted(OUT.iterdir()):
    if f.name != 'SHA256SUMS':
        print(hashlib.sha256(f.read_bytes()).hexdigest()[:12], f.stat().st_size, f.name)
