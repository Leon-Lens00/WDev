#!/usr/bin/env python3
"""v32n (06/12/2026): datos de objetos sin uso fuera (Leon: "borremos las sombras, y limpiar eso que no se usa").

podar(EXTRAIDO_DIR, J) -> {ext: (bytes_nuevos, [ids quitados])} para w3u/w3t/w3b/w3h/w3d/w3a/w3q. Sólo la tabla de
objetos propios; las modificaciones de objetos del juego se quedan. Un objeto propio vive si:
- su código sale en el script (literal '....' o palabra de 4 letras dentro de una cadena), en war3map.doo (decorado y
  destructibles colocados), en war3mapUnits.doo, w3i, Misc, Skin o Extra;
- es de la familia de 2 letras de un literal usado en una suma ('yi00' + raza * 256 + k) o de la familia de 3 letras
  de un literal guardado en una variable que luego se suma (códigos calculados: BonusMod BM_Raw[t] + i);
- lo nombra otro objeto vivo (campos de texto separados por comas, o enteros con forma de código).
Uso como script: objetos_v32n.py EXTRAIDO_DIR J  (sólo informa)
"""
import re
import struct
import sys
NIV = {'w3a', 'w3d', 'w3q'}


def lee(b, ext):
    niv = ext in NIV
    p = 4
    tablas = []
    for _ in range(2):
        n = struct.unpack_from('<I', b, p)[0]; p += 4
        objs = []
        for _ in range(n):
            a = p
            orig = b[p:p + 4].decode('latin-1'); new = b[p + 4:p + 8].decode('latin-1'); p += 8
            m = struct.unpack_from('<I', b, p)[0]; p += 4
            mods = []
            for _ in range(m):
                fid = b[p:p + 4].decode('latin-1'); t = struct.unpack_from('<I', b, p + 4)[0]; p += 8
                if niv:
                    p += 8
                if t == 0:
                    v = struct.unpack_from('<i', b, p)[0]; p += 4
                elif t in (1, 2):
                    v = struct.unpack_from('<f', b, p)[0]; p += 4
                elif t == 3:
                    e = b.index(b'\0', p); v = b[p:e].decode('latin-1'); p = e + 1
                else:
                    raise ValueError((ext, new, fid, t))
                p += 4
                mods.append((fid, t, v))
            objs.append({'orig': orig, 'id': new if new != '\0\0\0\0' else orig, 'mods': mods, 'raw': b[a:p]})
        tablas.append(objs)
    assert p == len(b), (ext, p, len(b))
    return struct.unpack_from('<I', b, 0)[0], tablas


def escribe(ver, tablas):
    out = [struct.pack('<I', ver)]
    for objs in tablas:
        out.append(struct.pack('<I', len(objs)))
        out += [o['raw'] for o in objs]
    return b''.join(out)


EXT = ('w3u', 'w3t', 'w3b', 'w3h', 'w3d', 'w3a', 'w3q')


def podar(S, J):
    S = str(S)
    T = {e: lee(open(S + '/war3map.' + e, 'rb').read(), e) for e in EXT}
    prop, orig = {}, {}
    for e in EXT:
        for o in T[e][1][1]:
            prop.setdefault(o['id'], []).append((e, o))
        for o in T[e][1][0]:
            orig.setdefault(o['id'], []).append((e, o))
    src = open(J, 'rb').read().decode('latin-1')
    lit = set(re.findall(r"'([^'\\]{4})'", src))
    cad = set(t for s in re.findall(r'"((?:[^"\\]|\\.)*)"', src) for t in re.findall(r'\b\w{4}\b', s))
    arit = set(re.findall(r"'([^'\\]{4})'\s*[+\-]", src)) | set(re.findall(r"[+\-]\s*'([^'\\]{4})'", src))
    b = open(S + '/war3map.doo', 'rb').read()
    v, sv, n = struct.unpack_from('<III', b, 4)
    assert (v, sv) == (8, 11)
    p, doo = 16, set()
    for _ in range(n):
        doo.add(b[p:p + 4].decode('latin-1'))
        p += 4 + 4 + 12 + 4 + 12 + 1 + 1
        tp, ns = struct.unpack_from('<iI', b, p)
        p += 8
        for _ in range(ns):
            k = struct.unpack_from('<I', b, p)[0]
            p += 4 + 8 * k
        p += 4
    p += 4
    for _ in range(struct.unpack_from('<I', b, p)[0]):
        doo.add(b[p + 4:p + 8].decode('latin-1'))
        p += 16
    otros = b''.join(open(S + '/' + f, 'rb').read() for f in ('war3mapUnits.doo', 'war3map.w3i', 'war3mapMisc.txt',
                                                              'war3mapSkin.txt', 'war3mapExtra.txt'))
    raiz = (lit | cad | doo | {x for x in prop if x.encode('latin-1') in otros}) & set(prop)
    pref2 = {a[:2] for a in arit}
    # Familia de 3 letras sólo para literales guardados en una variable que luego se suma (BM_Raw[t] + i).
    fam3 = set()
    for var, x in re.findall(r"set (\w+)(?:\[[^\]]*\])? = '([^'\\]{4})'", src):
        if re.search(r'\b%s\b(?:\[[^\]]*\])?\s*\+' % var, src):
            fam3.add(x[:3])
    raiz |= {i for i in prop if i[:2] in pref2 or i[:3] in fam3}

    def refs(o):
        r = set()
        for fid, t, val in o['mods']:
            if t == 3:
                r |= {x for x in re.findall(r'[^,\s]{4}', val) if x in prop}
            elif t == 0:
                x = struct.pack('>i', val).decode('latin-1')
                if x in prop:
                    r.add(x)
        return r
    vivos = set(raiz)
    cola = list(vivos) + list(orig)
    while cola:
        i = cola.pop()
        for e, o in prop.get(i, []) + orig.get(i, []):
            for x in refs(o):
                if x not in vivos:
                    vivos.add(x)
                    cola.append(x)
    out = {}
    for e in EXT:
        ver, (t0, t1) = T[e]
        quedan = [o for o in t1 if o['id'] in vivos]
        out[e] = (escribe(ver, (t0, quedan)), sorted(o['id'] for o in t1 if o['id'] not in vivos))
    return out


if __name__ == '__main__':
    for e, (b, q) in podar(sys.argv[1], sys.argv[2]).items():
        print(e, len(b), 'quitados', len(q), ' '.join(q))
