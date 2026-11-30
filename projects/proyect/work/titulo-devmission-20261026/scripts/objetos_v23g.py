#!/usr/bin/env python3
"""v23g (23/11/2026): daño y alcance de los enemigos (comunes, élites y jefes, de pattack y anteriores).

Leon, tras jugar v23f: "hay que reducir los danios de pegue" (elegido: enemigos -50 %) y "el modelo de acuerdo a su
escala ... le agregaremos alcance de ataque adicional, ya que al tener escala grande y tener el alcance de su forma
peque no queda bien" (elegido: todos los enemigos).
- Daño: la media (base + dados × (caras + 1) / 2) pasa a la mitad; se cambia la base y se dejan los dados.
- Alcance: + 36 × selección × (1 - 1 / escala), lo que crece el radio de selección al escalar el modelo (en v23c la
  selección se escaló en la misma proporción que el modelo). La adquisición sube si queda por debajo del alcance + 200.
Uso: objetos_v23g.py DIR_SLK IN_W3U OUT_W3U OUT_JSON (medias nuevas de los comunes, para Sup_Base)
"""
from pathlib import Path
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from slk_v23c import leer_slk

SLK, W_IN, W_OUT, J_OUT = (Path(a) for a in sys.argv[1:5])
COMUNES = ['nmcf', 'nlpr', 'ntrh', 'nmtw', 'nmsn', 'nlds', 'nmmu', 'nnsw', 'ntrg', 'ntrd']
IDS = COMUNES + [f'ne0{k}' for k in range(10)] + [f'nj0{k}' for k in range(2, 10)] + ['nj0A']
Z = b'\0\0\0\0'
armas = leer_slk(SLK / 'UnitWeapons.slk')

b = W_IN.read_bytes()
version, tablas = parse(b)
assert encode(version, tablas) == b
vistos, medias, informe = set(), {}, []
for t in tablas:
    for k, (orig, nuevo, mods) in enumerate(t):
        rid = (nuevo if nuevo.strip(b'\0') else orig).decode()
        if rid not in IDS:
            continue
        vistos.add(rid)
        base = orig.decode()
        m = {x[0]: x for x in mods}

        def val(c, fmt, defecto):
            return struct.unpack('<' + fmt, m[c][2])[0] if c in m else defecto

        def poner(c, tipo, fmt, v):
            nuevo_mod = (c, tipo, struct.pack('<' + fmt, v), Z)
            if c in m:
                mods[mods.index(m[c])] = nuevo_mod
            else:
                mods.append(nuevo_mod)
            m[c] = nuevo_mod

        dmg = val(b'ua1b', 'i', int(armas[base]['dmgplus1']))
        dados = val(b'ua1d', 'i', int(armas[base]['dice1']))
        caras = val(b'ua1s', 'i', int(armas[base]['sides1']))
        rango = val(b'ua1r', 'i', int(armas[base]['rangeN1']))
        acq = val(b'uacq', 'f', float(armas[base]['acquire']))
        # escala y selección: todos los tienen en el w3u desde v23c.
        assert b'usca' in m and b'ussc' in m, rid
        esc = val(b'usca', 'f', 0.)
        sel = val(b'ussc', 'f', 0.)
        media = dmg + dados * (caras + 1) / 2
        nb = max(0, round(media / 2 - dados * (caras + 1) / 2))
        extra = round(36 * sel * (1 - 1 / esc)) if esc > 1 else 0
        poner(b'ua1b', 0, 'i', nb)
        if extra:
            poner(b'ua1r', 0, 'i', rango + extra)
            if acq < rango + extra + 200:
                poner(b'uacq', 2, 'f', float(rango + extra + 200))
        nm = nb + dados * (caras + 1) / 2
        if rid in COMUNES:
            medias[rid] = nm
        informe.append(f'{rid} ({base}) daño {media:g} -> {nm:g}  alcance {rango} -> {rango + extra}  '
                       f'escala {esc:.2f} selección {sel:.2f}')
        t[k] = (orig, nuevo, mods)
assert vistos == set(IDS), set(IDS) - vistos
W_OUT.write_bytes(encode(version, tablas))
J_OUT.write_text(json.dumps(medias, indent=1))
print('\n'.join(informe))
