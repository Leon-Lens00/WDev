#!/usr/bin/env python3
"""v27u (30/11/2026): deja en un MDX 800 sólo las secuencias pedidas y quita las llaves de animación que caen fuera.

Leon: "las 81 copias verifica que no tengan animaciones inecesarias ya que para la presentacion solo usa sus stand y
attack". JefePres_Tick pide "attack" y encola "stand" por nombre (SetUnitAnimation/QueueUnitAnimation), nunca por
índice, así que quitar secuencias no cambia lo que se ve.

- elegir(nombres): por cada animación principal (stand, attack) las secuencias sin etiquetas ("Stand", "Stand - 2",
  "Attack 1"...), que son las que el juego sortea para una unidad sin etiquetas; si un modelo no tiene ninguna sin
  etiqueta, se guardan todas las de esa principal ("Attack Slam"...).
- recortar(b, conservar): SEQS sólo con esas; en cada pista animada (nodos, capas, animaciones de textura, GEOA,
  luces, adjuntos, emisores, cintas, cámaras) se quitan las llaves fuera de [inicio, fin] de las secuencias que quedan.
  Las pistas de secuencia global no se tocan. Una pista sin llaves se quita entera (el juego usa entonces el valor
  fijo, igual que cuando una secuencia no tiene llaves). Las marcas de eventos (KEVT) igual. Los tamaños de cada
  objeto se recalculan. El resto de bytes queda igual.
Uso: mdx_secuencias.py ENTRADA.mdx SALIDA.mdx   (imprime lo conservado y los bytes)
"""
import re
import struct
import sys

GLOBAL_NO = 0xFFFFFFFF
# Tamaño del valor por pista.
VAL = {b'KGTR': 12, b'KGSC': 12, b'KGRT': 16, b'KMTA': 4, b'KMTF': 4, b'KTAT': 12, b'KTAS': 12, b'KTAR': 16,
       b'KGAO': 4, b'KGAC': 12, b'KLAS': 4, b'KLAE': 4, b'KLAC': 12, b'KLAI': 4, b'KLBI': 4, b'KLBC': 12,
       b'KLAV': 4, b'KATV': 4, b'KPEE': 4, b'KPEG': 4, b'KPLN': 4, b'KPLT': 4, b'KPEL': 4, b'KPES': 4, b'KPEV': 4,
       b'KP2S': 4, b'KP2R': 4, b'KP2L': 4, b'KP2G': 4, b'KP2E': 4, b'KP2N': 4, b'KP2W': 4, b'KP2V': 4,
       b'KRHA': 4, b'KRHB': 4, b'KRAL': 4, b'KRCO': 12, b'KRTX': 4, b'KRVS': 4, b'KCTR': 12, b'KTTR': 12,
       b'KCRL': 4}


class Recorte:
    def __init__(self, tramos):
        self.tramos = tramos
        self.llaves_fuera = 0

    def dentro(self, t):
        return any(a <= t <= b for a, b in self.tramos)

    def pistas(self, b, i, fin):
        """Pistas seguidas desde i hasta fin; devuelve los bytes nuevos."""
        out = bytearray()
        while i < fin:
            tag = b[i:i + 4]
            assert tag in VAL, ('pista desconocida', tag, i)
            n, interp, gid = struct.unpack_from('<IiI', b, i + 4)
            vs = VAL[tag]
            paso = 4 + vs * (3 if interp > 1 else 1)
            j = i + 16
            llaves = [b[j + k * paso:j + (k + 1) * paso] for k in range(n)]
            i = j + n * paso
            if gid == GLOBAL_NO:
                quedan = [x for x in llaves if self.dentro(struct.unpack_from('<i', x)[0])]
                self.llaves_fuera += n - len(quedan)
            else:
                quedan = llaves
            if quedan:
                out += tag + struct.pack('<IiI', len(quedan), interp, gid) + b''.join(quedan)
        assert i == fin, (i, fin)
        return bytes(out)

    def nodo(self, b, i):
        """Nodo con tamaño propio (96 bytes fijos y sus pistas). Devuelve (bytes nuevos, fin)."""
        sz = struct.unpack_from('<I', b, i)[0]
        fin = i + sz
        cuerpo = b[i + 4:i + 96] + self.pistas(b, i + 96, fin)
        return struct.pack('<I', len(cuerpo) + 4) + cuerpo, fin


def elegir(nombres):
    principales = {}
    for k, s in enumerate(nombres):
        pal = re.findall(r'[a-z]+', s.lower())
        if not pal or pal[0] not in ('stand', 'attack'):
            continue
        principales.setdefault(pal[0], []).append((k, len(pal) == 1))
    quedan = set()
    for p, l in principales.items():
        limpias = [k for k, solo in l if solo]
        quedan |= set(limpias or [k for k, _ in l])
    if 'attack' not in principales:
        # Sin "Attack" (sólo "Spell Attack"...): se guardan las que nombran attack, para que el juego elija lo mismo.
        quedan |= {k for k, s in enumerate(nombres) if 'attack' in re.findall(r'[a-z]+', s.lower())}
    return sorted(quedan)


def recortar(b, conservar=None):
    assert b[:4] == b'MDLX'
    trozos, i = [], 4
    while i < len(b):
        t, n = b[i:i + 4], struct.unpack_from('<I', b, i + 4)[0]
        trozos.append((t, b[i + 8:i + 8 + n]))
        i += 8 + n
    assert i == len(b)
    d = dict(trozos)
    assert struct.unpack_from('<I', d[b'VERS'])[0] == 800
    seqs = d[b'SEQS']
    assert len(seqs) % 132 == 0
    nombres = [seqs[k:k + 80].split(b'\0')[0].decode('latin-1') for k in range(0, len(seqs), 132)]
    if conservar is None:
        conservar = elegir(nombres)
    assert conservar, nombres
    tramos = [struct.unpack_from('<2I', seqs, k * 132 + 80) for k in conservar]
    r = Recorte(tramos)
    salida = []
    for t, c in trozos:
        if t == b'SEQS':
            c = b''.join(seqs[k * 132:(k + 1) * 132] for k in conservar)
        elif t in (b'BONE', b'HELP', b'LITE', b'ATCH', b'PREM', b'PRE2', b'RIBB', b'EVTS', b'CLID', b'MTLS',
                   b'TXAN', b'GEOA', b'CAMS'):
            c = objetos(t, c, r)
        salida.append(t + struct.pack('<I', len(c)) + c)
    return b'MDLX' + b''.join(salida), [nombres[k] for k in conservar], nombres, r.llaves_fuera


def objetos(t, c, r):
    out, i = bytearray(), 0
    while i < len(c):
        if t in (b'BONE', b'HELP', b'CLID', b'EVTS'):
            nodo, j = r.nodo(c, i)
            if t == b'BONE':
                out += nodo + c[j:j + 8]
                i = j + 8
            elif t == b'HELP':
                out += nodo
                i = j
            elif t == b'CLID':
                tipo = struct.unpack_from('<I', c, j)[0]
                extra = {0: 24, 1: 24, 2: 16, 3: 28}[tipo]
                out += nodo + c[j:j + 4 + extra]
                i = j + 4 + extra
            else:   # EVTS: nodo y, si hay, KEVT con sus tiempos
                out += nodo
                i = j
                if c[i:i + 4] == b'KEVT':
                    n, gid = struct.unpack_from('<II', c, i + 4)
                    ts = struct.unpack_from('<%di' % n, c, i + 12)
                    if gid == GLOBAL_NO:
                        q = [x for x in ts if r.dentro(x)]
                        r.llaves_fuera += n - len(q)
                    else:
                        q = list(ts)
                    out += b'KEVT' + struct.pack('<II', len(q), gid) + struct.pack('<%di' % len(q), *q)
                    i += 12 + 4 * n
            continue
        sz = struct.unpack_from('<I', c, i)[0]
        fin = i + sz
        if t == b'MTLS':
            cab = c[i + 4:i + 16]
            assert c[i + 12:i + 16] == b'LAYS'
            nl = struct.unpack_from('<I', c, i + 16)[0]
            j, capas = i + 20, bytearray()
            for _ in range(nl):
                lsz = struct.unpack_from('<I', c, j)[0]
                lc = c[j + 4:j + 28] + r.pistas(c, j + 28, j + lsz)
                capas += struct.pack('<I', len(lc) + 4) + lc
                j += lsz
            assert j == fin
            cuerpo = cab + struct.pack('<I', nl) + capas
        elif t == b'TXAN':
            cuerpo = r.pistas(c, i + 4, fin)
        elif t == b'GEOA':
            cuerpo = c[i + 4:i + 28] + r.pistas(c, i + 28, fin)
        elif t == b'CAMS':
            cuerpo = c[i + 4:i + 120] + r.pistas(c, i + 120, fin)
        else:
            nodo, j = r.nodo(c, i + 4)
            fijo = {b'LITE': 44, b'ATCH': 264, b'PREM': 284, b'PRE2': 171, b'RIBB': 52}[t]
            cuerpo = nodo + c[j:j + fijo] + r.pistas(c, j + fijo, fin)
        out += struct.pack('<I', len(cuerpo) + 4) + cuerpo
        i = fin
    assert i == len(c), (t, i, len(c))
    return bytes(out)


if __name__ == '__main__':
    src = open(sys.argv[1], 'rb').read()
    nb, quedan, todas, fuera = recortar(src)
    open(sys.argv[2], 'wb').write(nb)
    print('%s: %d -> %d bytes; %d de %d secuencias (%s); %d llaves fuera' % (
        sys.argv[1], len(src), len(nb), len(quedan), len(todas), ', '.join(quedan), fuera))
