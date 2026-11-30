#!/usr/bin/env python3
"""v23e (23/11/2026): utilidades MDX (v800) para los enemigos de pattack.

- geosets_medibles: geosets que cuentan para encuadrar la presentación del jefe: visibles al empezar Stand (GEOA),
  sin brillo de equipo (textura reemplazable 2, el brillo de héroe), sin vísceras (gutz) ni estelas de agua (wake).
  En v23d se medía todo menos gutz/wake y el brillo de héroe o piezas ocultas (rocas del gigante, aura del brujo)
  ensanchaban la caja: los jefes salían pequeños (Leon: "salen pequeñion las unidades").
- sin_brillo: los geosets con textura reemplazable 2 quedan con alfa 0 (estático y en cada clave de KGAO).
  Leon: "al matias y maxmasho hay que remover el glow de heroe de su modelo".
- retexturar: cambia una ruta de TEXS (campo de 260 bytes).
"""
import struct

NONE = 0xFFFFFFFF


def chunks(b):
    assert b[:4] == b'MDLX'
    out, o = [], 4
    while o < len(b):
        t, n = bytes(b[o:o + 4]), struct.unpack_from('<I', b, o + 4)[0]
        out.append((t, o + 8, n))
        o += 8 + n
    assert o == len(b)
    return out


def chunk(b, tag):
    r = [(o, n) for t, o, n in chunks(b) if t == tag]
    return r[0] if r else (None, 0)


def texs(b):
    o, n = chunk(b, b'TEXS')
    assert n % 268 == 0
    return [(struct.unpack_from('<I', b, o + i)[0], bytes(b[o + i + 4:o + i + 264]).split(b'\0')[0].decode('latin-1'))
            for i in range(0, n, 268)]


def materiales(b):
    """Por material, las texturas de todas sus capas."""
    o, n = chunk(b, b'MTLS')
    out, q = [], o
    while q < o + n:
        tam = struct.unpack_from('<I', b, q)[0]
        assert b[q + 12:q + 16] == b'LAYS'
        k = struct.unpack_from('<I', b, q + 16)[0]
        c, capas = q + 20, []
        for _ in range(k):
            lt = struct.unpack_from('<I', b, c)[0]
            capas.append(struct.unpack_from('<I', b, c + 12)[0])
            c += lt
        assert c == q + tam
        out.append(capas)
        q += tam
    assert q == o + n
    return out


def geosets(b):
    """Por geoset: (material, vértices de la pose de unión como lista de tuplas)."""
    o, n = chunk(b, b'GEOS')
    out, q = [], o
    while q < o + n:
        tam = struct.unpack_from('<I', b, q)[0]
        assert b[q + 4:q + 8] == b'VRTX'
        k = struct.unpack_from('<I', b, q + 8)[0]
        g = bytes(b[q:q + tam])
        i = g.index(b'MATS')
        m = struct.unpack_from('<I', g, i + 4)[0]
        mat = struct.unpack_from('<I', g, i + 8 + 4 * m)[0]
        out.append((mat, [struct.unpack_from('<3f', g, 12 + 12 * j) for j in range(k)]))
        q += tam
    assert q == o + n
    return out


def geoa(b):
    """Por animación de geoset: geoset, offset del alfa estático y claves de KGAO [(offset del valor, tiempo, valor)]."""
    o, n = chunk(b, b'GEOA')
    out, q = [], o
    if o is None:
        return out
    while q < o + n:
        tam = struct.unpack_from('<I', b, q)[0]
        gid = struct.unpack_from('<I', b, q + 24)[0]
        claves, gs, c = [], NONE, q + 28
        while c < q + tam:
            tag = bytes(b[c:c + 4])
            k, interp, gsq = struct.unpack_from('<III', b, c + 4)
            dim = 1 if tag == b'KGAO' else 3
            assert tag in (b'KGAO', b'KGAC'), tag
            paso = 4 + 4 * dim * (3 if interp > 1 else 1)
            if tag == b'KGAO':
                gs = gsq
                claves = [(c + 16 + j * paso + 4, struct.unpack_from('<I', b, c + 16 + j * paso)[0],
                           struct.unpack_from('<f', b, c + 16 + j * paso + 4)[0]) for j in range(k)]
            c += 16 + k * paso
        assert c == q + tam
        out.append({'geoset': gid, 'alfa': q + 4, 'claves': claves, 'global': gs})
        q += tam
    assert q == o + n
    return out


def stand(b):
    """Intervalo de la primera secuencia Stand."""
    o, n = chunk(b, b'SEQS')
    for i in range(o, o + n, 132):
        nom = bytes(b[i:i + 80]).split(b'\0')[0].decode('latin-1')
        if nom.lower().startswith('stand'):
            return struct.unpack_from('<II', b, i + 80)
    raise ValueError('sin Stand')


def alfa_en(b, a, t, ini, fin):
    """Alfa en el tiempo t de la secuencia [ini, fin]: sin claves dentro, el alfa estático (como el visor y el juego:
    el cuerpo del Ghoul sólo tiene claves fuera de Stand y se ve); con claves, la última anterior o la primera."""
    est = struct.unpack_from('<f', b, a['alfa'])[0]
    if a['global'] != NONE:
        return a['claves'][0][2] if a['claves'] else est
    dentro = [(kt, kv) for _, kt, kv in a['claves'] if ini <= kt <= fin]
    if not dentro:
        return est
    v = dentro[0][1]
    for kt, kv in dentro:
        if kt <= t:
            v = kv
    return v


def brillos(b):
    """Índices de geosets cuyo material usa la textura reemplazable 2 (brillo de héroe)."""
    tx, mt = texs(b), materiales(b)
    return {g for g, (mat, _) in enumerate(geosets(b)) if any(tx[t][0] == 2 for t in mt[mat] if t < len(tx))}


def geosets_medibles(b):
    tx, mt, gs = texs(b), materiales(b), geosets(b)
    ini, fin = stand(b)
    ocultos = {a['geoset'] for a in geoa(b) if alfa_en(b, a, ini, ini, fin) <= 0.01}
    fuera = brillos(b) | ocultos
    out = []
    for g, (mat, v) in enumerate(gs):
        rutas = [tx[t][1].lower() for t in mt[mat] if t < len(tx)]
        if g in fuera or any('gutz' in r or 'wake' in r for r in rutas):
            continue
        out.append(g)
    return out


def sin_brillo(b):
    b = bytearray(b)
    br = brillos(b)
    hechos = set()
    for a in geoa(b):
        if a['geoset'] in br:
            struct.pack_into('<f', b, a['alfa'], 0.)
            for off, _, _ in a['claves']:
                struct.pack_into('<f', b, off, 0.)
            hechos.add(a['geoset'])
    assert br and hechos == br, (br, hechos)
    return bytes(b), sorted(br)


def retexturar(b, vieja, nueva):
    b = bytearray(b)
    o, n = chunk(b, b'TEXS')
    hechos = 0
    for i in range(o, o + n, 268):
        if bytes(b[i + 4:i + 264]).split(b'\0')[0].lower() == vieja.lower():
            b[i + 4:i + 264] = nueva.ljust(260, b'\0')
            hechos += 1
    assert hechos == 1, (vieja, hechos)
    return bytes(b)
