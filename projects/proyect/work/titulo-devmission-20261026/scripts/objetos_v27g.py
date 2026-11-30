#!/usr/bin/env python3
"""v27g (28/11/2026): objetos de Ivan como personaje elegible (celda 2 de la selección), sobre los de v27f.

- hIvb (cuerpo y controlador): copia de h006 (Cairne) con Kael.mdl, icono BTNHeroBloodElfPrince y nombre Ivan. El
  'hIva' de -ivan (v16t) sigue igual para el comando de prueba.
- dpi2 (retrato del panel): copia de dpg2 con war3mapImported\\RetratoIvan.mdx (retrato_ivan_v27g.cjs).
- hMfI (frente del MVP): copia de hMf1 con war3mapImported\\MvpFrenteIvan.mdl (mvp_frente.cjs + mvp_limpio.cjs).
- hbiI (barra de vida): copia de hbi1 con UI\\HealthBarsHorizontal\\HealthIconIvan.mdx (HealthIconTauren con el icono).
- DT4I (icono de la celda): copia de DT2R con BTNHeroBloodElfPrince.
- Puentes del controlador AIq1-AIq4 (Q W E R), copias de ACb1/ACb5/ACb3/ACb4 (misma casilla y orden de botón);
  la W y la E sin blanco. AIqP (pasiva, sin botón) copia de ACbP. Cartas DL0F-DL0J con el icono de cada técnica.
Uso: objetos_v27g.py ENTRADA.w3u ENTRADA.w3a ENTRADA.w3b SALIDA.w3u SALIDA.w3a SALIDA.w3b
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

u_in, a_in, b_in, u_out, a_out, b_out = sys.argv[1:7]
Z = b'\0\0\0\0'
I = lambda v: struct.pack('<i', v)
R = lambda v: struct.pack('<f', v)
S = lambda v: v.encode('utf-8')
BTN = 'ReplaceableTextures\\CommandButtons\\'
ICONO = S(BTN + 'BTNHeroBloodElfPrince.blp')

uver, utab = parse(Path(u_in).read_bytes())
aver, atab = parse_w3a(Path(a_in).read_bytes())
bver, btab = parse(Path(b_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes()
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
assert encode(bver, btab) == Path(b_in).read_bytes()
U = {r[1]: r for r in utab[1]}
A = {r[1]: r for r in atab[1]}
B = {r[1]: r for r in btab[1]}


def copia_u(i, nid, cambios, nuevos=()):
    base, _, mods = U[i]
    assert nid not in U, nid
    assert {m[0] for m in mods} >= set(cambios), (i, set(cambios) - {m[0] for m in mods})
    fila = (base, nid, [(mid, ty, cambios.get(mid, v), end) for mid, ty, v, end in mods] + list(nuevos))
    utab[1].append(fila)
    U[nid] = fila


copia_u(b'h006', b'hIvb', {b'umdl': S('units\\human\\Kael\\Kael.mdl'), b'uico': ICONO, b'unam': S('Ivan')},
        [(b'upro', 3, S('Ivan'), Z)])
copia_u(b'dpg2', b'dpi2', {b'umdl': S('war3mapImported\\RetratoIvan.mdx'), b'unam': S('Retrato Ivan (v27g)')})
copia_u(b'hMf1', b'hMfI', {b'umdl': S('war3mapImported\\MvpFrenteIvan.mdl'), b'unam': S('Ivan MVP')})
copia_u(b'hbi1', b'hbiI', {b'umdl': S('UI\\HealthBarsHorizontal\\HealthIconIvan.mdx'), b'unam': S('Health icon Ivan')})

# --- puentes: copia de, nombre, tecla, icono, objetivo (0 inmediato, 2 punto), recarga, texto ---
PUENTE = {
    b'AIq1': (b'ACb1', 'Lightning Avenger', 'Q', 'BTNChainLightning.blp', 2, 20.,
              'Un rayo sale hacia el punto (hasta 1500) y salta entre enemigos: 4 en T1 y uno más por tier '
              '(10 en T7). Cada salto daña al enemigo y a los de su lado.'),
    b'AIq2': (b'ACb5', 'Boreas', 'W', 'BTNGlacier.blp', 0, 30.,
              'Nova de hielo alrededor de Ivan: daña y frena 3 s a los enemigos; los del centro quedan congelados '
              '1 s. El radio crece con el tier.'),
    b'AIq3': (b'ACb3', 'Energy Shield', 'E', 'BTNNeutralManaShield.blp', 0, 30.,
              'Un escudo absorbe el daño durante 6 s. Al romperse o al acabar suelta una onda que daña, empuja y '
              'aturde 1 s a los enemigos de alrededor.'),
    b'AIq4': (b'ACb4', "Twilight's Eve", 'R', 'BTNStarfall.blp', 2, 90.,
              'Definitiva rápida, sin cinemática. Un láser cae sobre el punto y estalla en una explosión enorme: '
              'mucho daño en área y frena 3 s a los que sobreviven.'),
}
for bid, (de, nom, tecla, arte, obj, cd, desc) in PUENTE.items():
    CAMBIO = {b'anam': S('Ivan: ' + nom), b'ahky': S(tecla), b'aart': S(BTN + arte),
              b'atp1': S(f'{nom} (|cffffcc00{tecla}|r)'),
              b'aub1': S(desc + f'|n|n|cff808080Recarga {cd:g} s, sin maná.|r'),
              b'acdn': R(cd), b'amcs': I(0), b'Ncl2': I(obj)}
    assert bid not in A, bid
    base, _, mods = A[de]
    assert {m[0] for m in mods} >= set(CAMBIO), (bid, set(CAMBIO) - {m[0] for m in mods})
    fila = (base, bid, [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods])
    atab[1].append(fila)
    A[bid] = fila
base, _, mods = A[b'ACbP']
CAMBIO = {b'anam': S('Ivan: Chispa arcana'), b'aart': S(BTN + 'BTNOrbOfLightning.blp'),
          b'atp1': S('Chispa arcana (pasiva)'),
          b'aub1': S('Al acertar con las armas, un rayo cae sobre el enemigo con más vida y daña en área; salta a 2 '
                     'enemigos más y uno más cada 2 tiers.')}
assert b'AIqP' not in A and {m[0] for m in mods} >= set(CAMBIO)
atab[1].append((base, b'AIqP', [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods]))

# --- icono de la celda y cartas (btxf) ---
for de, nid, tex, nom in [(b'DT2R', b'DT4I', ICONO, S('BTN Ivan')),
                          (b'DL07', b'DL0F', S(BTN + 'BTNStarfall.blp'), S('Carta AIq4')),
                          (b'DL07', b'DL0G', S(BTN + 'BTNOrbOfLightning.blp'), S('Carta AIqP')),
                          (b'DL07', b'DL0H', S(BTN + 'BTNChainLightning.blp'), S('Carta AIq1')),
                          (b'DL07', b'DL0I', S(BTN + 'BTNGlacier.blp'), S('Carta AIq2')),
                          (b'DL07', b'DL0J', S(BTN + 'BTNNeutralManaShield.blp'), S('Carta AIq3'))]:
    base, _, mods = B[de]
    assert nid not in B and {m[0] for m in mods} >= {b'btxf', b'bnam'}, nid
    fila = (base, nid, [(mid, ty, tex if mid == b'btxf' else nom if mid == b'bnam' else v, end) for mid, ty, v, end in mods])
    btab[1].append(fila)
    B[nid] = fila

us, As, bs = encode(uver, utab), encode_w3a(aver, atab), encode(bver, btab)
assert encode(*parse(us)) == us and encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
for p, b in [(u_out, us), (a_out, As), (b_out, bs)]:
    Path(p).write_bytes(b)
print('w3u +4, w3a +5, w3b +6')
