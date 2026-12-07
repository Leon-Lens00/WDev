#!/usr/bin/env python3
"""30/11/2026 (v27w): crea un MPQ v1 con los archivos dados, para quitar cientos de archivos de una vez (wc3ctl mpq remove
reconstruye el mapa entero por cada uno: ~7 s x 436 en v27w). Formato clásico: cabecera de 32 bytes, sectores de 4096
comprimidos con zlib (0x02) cuando ocupan menos, tablas de hash y de bloques cifradas, sin cifrar archivos ni
(attributes). Después se pasa por `wc3ctl mpq rebuild` y se compara por bytes con el original.
Uso: mpq_crear.py LISTA.tsv SALIDA.mpq     (LISTA: nombre MPQ con \\ <TAB> archivo en disco; incluir (listfile))
"""
import struct
import sys
import zlib
from pathlib import Path

TABLA = [0] * 0x500
# Tabla estándar de cifrado de MPQ (índice = i + 0x100 * j).
_s = 0x00100001
for i in range(256):
    idx = i
    for _ in range(5):
        _s = (_s * 125 + 3) % 0x2AAAAB
        t1 = (_s & 0xFFFF) << 16
        _s = (_s * 125 + 3) % 0x2AAAAB
        TABLA[idx] = t1 | (_s & 0xFFFF)
        idx += 0x100


def hash_s(s, tipo):
    s1, s2 = 0x7FED7FED, 0xEEEEEEEE
    for c in s.upper().encode('latin-1'):
        s1 = (TABLA[(tipo << 8) + c] ^ (s1 + s2)) & 0xFFFFFFFF
        s2 = (c + s1 + s2 + (s2 << 5) + 3) & 0xFFFFFFFF
    return s1


def cifra(datos, clave):
    n = len(datos) // 4
    v = list(struct.unpack('<%dI' % n, datos))
    s2 = 0xEEEEEEEE
    for i in range(n):
        s2 = (s2 + TABLA[0x400 + (clave & 0xFF)]) & 0xFFFFFFFF
        c = v[i]
        v[i] = (c ^ (clave + s2)) & 0xFFFFFFFF
        clave = ((((~clave) << 0x15) + 0x11111111) | (clave >> 0x0B)) & 0xFFFFFFFF
        s2 = (c + s2 + (s2 << 5) + 3) & 0xFFFFFFFF
    return struct.pack('<%dI' % n, *v)


def descifra(datos, clave):
    n = len(datos) // 4
    v = list(struct.unpack('<%dI' % n, datos))
    s2 = 0xEEEEEEEE
    for i in range(n):
        s2 = (s2 + TABLA[0x400 + (clave & 0xFF)]) & 0xFFFFFFFF
        c = (v[i] ^ (clave + s2)) & 0xFFFFFFFF
        v[i] = c
        clave = ((((~clave) << 0x15) + 0x11111111) | (clave >> 0x0B)) & 0xFFFFFFFF
        s2 = (c + s2 + (s2 << 5) + 3) & 0xFFFFFFFF
    return struct.pack('<%dI' % n, *v)


SECTOR = 4096


def empaqueta(d):
    """Sectores con tabla de desplazamientos; cada sector zlib (0x02) si ocupa menos, si no tal cual."""
    ns = (len(d) + SECTOR - 1) // SECTOR
    if ns == 0:
        return b'', 0x80000000          # vacío: existe, sin datos
    partes, off = [], 4 * (ns + 1)
    tabla = [off]
    for i in range(ns):
        s = d[i * SECTOR:(i + 1) * SECTOR]
        z = b'\x02' + zlib.compress(s, 9)
        p = z if len(z) < len(s) else s
        partes.append(p)
        off += len(p)
        tabla.append(off)
    return struct.pack('<%dI' % (ns + 1), *tabla) + b''.join(partes), 0x80000200


def main():
    filas = [l.rstrip('\n').split('\t') for l in open(sys.argv[1], encoding='latin-1') if l.strip()]
    nombres = [f[0] for f in filas]
    assert len(set(n.upper() for n in nombres)) == len(nombres), 'nombres repetidos'
    nh = 1
    while nh < len(filas) * 2:
        nh *= 2
    nh = max(nh, 4096)
    cuerpo, bloques = [], []
    pos = 32
    for n, ruta in filas:
        d = Path(ruta).read_bytes()
        b, fl = empaqueta(d)
        bloques.append((pos, len(b), len(d), fl))
        cuerpo.append(b)
        pos += len(b)
    hashes = [(0xFFFFFFFF, 0xFFFFFFFF, 0xFFFF, 0xFF, 0xFFFFFFFF)] * nh
    hashes = list(hashes)
    for k, n in enumerate(nombres):
        i = hash_s(n, 0) & (nh - 1)
        while hashes[i][4] != 0xFFFFFFFF:
            i = (i + 1) & (nh - 1)
        hashes[i] = (hash_s(n, 1), hash_s(n, 2), 0, 0, k)
    ht = b''.join(struct.pack('<IIHBBI', a, b, loc, 0, 0, blk) if blk != 0xFFFFFFFF else
                  struct.pack('<IIHBBI', 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFF, 0xFF, 0xFF, 0xFFFFFFFF)
                  for a, b, loc, _, blk in hashes)
    bt = b''.join(struct.pack('<IIII', *x) for x in bloques)
    ht_pos, bt_pos = pos, pos + len(ht)
    total = bt_pos + len(bt)
    cab = struct.pack('<4sIIHHIIII', b'MPQ\x1a', 32, total, 0, 3, ht_pos, bt_pos, nh, len(bloques))
    with open(sys.argv[2], 'wb') as f:
        f.write(cab)
        for b in cuerpo:
            f.write(b)
        f.write(cifra(ht, hash_s('(hash table)', 3)))
        f.write(cifra(bt, hash_s('(block table)', 3)))
    # Comprobación propia: releer cada archivo por su nombre.
    a = Path(sys.argv[2]).read_bytes()
    h2 = descifra(a[ht_pos:ht_pos + len(ht)], hash_s('(hash table)', 3))
    b2 = descifra(a[bt_pos:bt_pos + len(bt)], hash_s('(block table)', 3))
    assert h2 == ht and b2 == bt
    for n, ruta in filas:
        i = hash_s(n, 0) & (nh - 1)
        while True:
            x1, x2, _, _, _, blk = struct.unpack_from('<IIHBBI', h2, i * 16)
            assert blk != 0xFFFFFFFF, n
            if x1 == hash_s(n, 1) and x2 == hash_s(n, 2):
                break
            i = (i + 1) & (nh - 1)
        o, cs, fs, fl = struct.unpack_from('<IIII', b2, blk * 16)
        d = Path(ruta).read_bytes()
        if fs:
            ns = (fs + SECTOR - 1) // SECTOR
            t = struct.unpack_from('<%dI' % (ns + 1), a, o)
            out = b''
            for k in range(ns):
                s = a[o + t[k]:o + t[k + 1]]
                tam = min(SECTOR, fs - k * SECTOR)
                out += zlib.decompress(s[1:]) if len(s) < tam else s
            assert out == d, n
    print('mpq_crear: %d archivos, %d bytes, hash %d' % (len(filas), total, nh))


main()
