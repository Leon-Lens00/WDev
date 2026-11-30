#!/usr/bin/env python3
"""v24r (26/11/2026), sobre el j de v24q: 7 tiers en armas y mutaciones.

Pedido de Leon del 26/11 (segunda parte): T6 naranja ("tipo fuego") y T7 rojo; las cartas a 7 tiers van en v24s.
- Armas: índice w = c*7 + t - 1 (antes c*6). Todos los arrays por arma (Arm_* de Arm_Datos, Son_Arma y los índices
  literales del tutorial y de Vidas_AlSalir) pasan al índice nuevo; se añade un arma T7 por categoría (8000 de oro).
- Topes de tier a 7: Subir tier (mano de Armas, recomprobación de la mano del héroe y Cua_Hacer), ArmC_Subir,
  ArmC_Des y la subida al pasar de mapa (Arm_AlDia). La calidad de la carta Subir tier a T6/T7 sigue en 6 (v24s).
- Color: T6 naranja fd7a00 y T7 rojo fd0006 (Arm_TierTexto, Arm_ColorTier "Orange"; mutaciones igual).
- Balas T6: modelos naranjas de efectos_v24r.cjs (Shot/Shot II/Firebrand Orange ya estaban); misil T6 =
  InterceptorShellNaranja, T7 = InterceptorShell6 (la roja).
- Misiles T7 también a la mitad de intervalo (como v24q).
- Mutaciones: 7 niveles (Mut_Val 1, 2, 3, 4, 5, 7, 9); textos "/7"; Mut_Parte con octavo/noveno/décimo
  (antes el valor 7 decía "noveno" aunque el reparto era 1 de cada 8).
La tienda vieja y la del tutorial (apagadas) siguen enseñando 6 filas, con el índice nuevo.
Uso: v24r.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    i = src.index('\nfunction ' + nombre + ' takes') + 1
    j = src.index('\nendfunction', i) + len('\nendfunction')
    return i, j


def en_funcion(nombre, viejo, nuevo, veces=1):
    global src
    i, j = funcion(nombre)
    cuerpo = src[i:j]
    viejo, nuevo = U(viejo), U(nuevo)
    assert cuerpo.count(viejo) == veces, (nombre, cuerpo.count(viejo), viejo[:120])
    src = src[:i] + cuerpo.replace(viejo, nuevo) + src[j:]


nuevo_w = lambda n: (n // 6) * 7 + n % 6

# 1. Índices literales de los arrays por arma (Arm_Datos, Vidas_AlSalir, tutorial) y de Son_Arma.
CAMPOS = 'Nombre Rasgo Coment Anio Mag Res Perd Precio Perfora Int Dano Disp Rec Crit Area Alc Vel Tipo'.split()
pat = re.compile(r'\b(Arm_(?:' + '|'.join(CAMPOS) + r')|Son_Arma)\[(\d+)\]')
vistos = set()


def remap(m):
    n = int(m.group(2))
    assert n <= 41, m.group(0)
    vistos.add((m.group(1), n))
    return f'{m.group(1)}[{nuevo_w(n)}]'


src = pat.sub(remap, src)
assert all((f'Arm_{c}', n) in vistos for c in CAMPOS for n in range(42)), 'faltan datos de armas'
assert len([1 for a, n in vistos if a == 'Son_Arma']) == 36, sorted(n for a, n in vistos if a == 'Son_Arma')

# 2. Expresiones de índice c*6 + t - 1 y w / 6.
for viejo, nuevo, veces in [
    ('Arm_Cat[p] * 6 + Arm_Tier[p * 7 + Arm_Cat[p]] - 1', 'Arm_Cat[p] * 7 + Arm_Tier[p * 7 + Arm_Cat[p]] - 1', 1),
    ('c * 6 + t - 1', 'c * 7 + t - 1', 4),
    ('w / 6', 'w / 7', 8),
    ('ModuloInteger(w, 6)', 'ModuloInteger(w, 7)', 3),
    ('k * 6 + Arm_Tier[a] - 1', 'k * 7 + Arm_Tier[a] - 1', 2),
    ('c * 6 + Arm_Tier[i] - 1', 'c * 7 + Arm_Tier[i] - 1', 8),
    ('c * 6 + k\n', 'c * 7 + k\n', 2),
    ('c * 6 + have - 1', 'c * 7 + have - 1', 1),
    ('e * 6 + t - 1', 'e * 7 + t - 1', 4),
    ('e * 6 + Arm_Tier[p * 7 + e] - 1', 'e * 7 + Arm_Tier[p * 7 + e] - 1', 1),
    ('Shop_Cat[p] * 6 + Arm_Tier[i] - 1', 'Shop_Cat[p] * 7 + Arm_Tier[i] - 1', 1),
    ('c * 6 + Tut_STier[c] - 1', 'c * 7 + Tut_STier[c] - 1', 3),
    ('c * 6 + Tut_SFila - 1', 'c * 7 + Tut_SFila - 1', 1),
]:
    cambia(viejo, nuevo, veces)

# 3. Armas T7 (índice c*7 + 6). Daño ~1,6 veces el T6 en las de fuego; precio 8000.
T7 = [
    # c, nombre, rasgo, comentario, año, mag, res, perd, perfora, int, daño, disp, rec, crit, área, alc, vel
    (0, 'Starstreak', '|cff7fd4ffAlcance 1200|r, área 300, busca a 350, bala 1000',
     'Tres dardos a la vez. No hay coraza que lo pare.', 1997, 4, 40, 1, 0, 0.8, 1912., 0., 2.5, 0., 300., 1200., 1000.),
    (1, 'KRISS Vector', '|cff7fd4ffAlcance 1250|r, crítico 20%, bala 1900',
     'Casi no patea. Vacía el cargador antes de que caigan.', 2009, 55, 550, 1, 0, 0.0833, 210., 4., 1.4, 0.2, 0., 1250., 1900.),
    (2, 'HK416', '|cff7fd4ffAlcance 1800|r, atraviesa 1, crítico 20%, bala 2520',
     'La heredera de los fusiles de asalto. Firme hasta el último tiro.', 2005, 50, 500, 1, 1, 0.0606, 297., 2., 1.6, 0.2, 0., 1800., 2520.),
    (3, 'CheyTac M200', '|cff7fd4ffAlcance 2500|r, atraviesa 8, crítico 40%, bala 3120',
     'Alcanza lo que ni se ve. Un disparo, una fila menos.', 2001, 12, 150, 1, 8, 1., 2517., 0., 1.6, 0.4, 0., 2500., 3120.),
    (4, 'AA-12', '|cff7fd4ffAlcance 850|r, atraviesa 6, 3 perdigones grandes, en abanico, bala 3400',
     'Escopeta automática. Una tormenta de plomo sin pausa.', 2005, 16, 160, 3, 6, 0.6667, 1342., 8., 1.5, 0., 0., 850., 3400.),
    (5, 'Karambit táctico', 'Cono 270',
     'Curva como una garra. Corta antes de que lo veas.', 2003, 0, 0, 1, 0, 0.0938, 315., 0., 0., 0., 270., 0., 0.),
    (6, 'DM51', '|cff7fd4ffAlcance 1100|r, área 340, bala 1200',
     'Granada con funda de metralla. Barre todo el círculo.', 1975, 12, 110, 1, 0, 0.2222, 466., 0., 0.6, 0., 340., 1100., 1200.),
]


def real(v):
    s = repr(float(v))
    return s[:-1] if s.endswith('.0') else s


bloque = '    // v24r: armas T7 (índice c * 7 + 6).\n'
for c, nom, rasgo, com, anio, mag, res, perd, perf, it, dano, disp, rec, crit, area, alc, vel in T7:
    w = c * 7 + 6
    for campo, v in [('Nombre', f'"{nom}"'), ('Rasgo', f'"{rasgo}"'), ('Coment', f'"{com}"'), ('Anio', anio),
                     ('Mag', mag), ('Res', res), ('Perd', perd), ('Precio', 8000), ('Perfora', perf),
                     ('Int', real(it)), ('Dano', real(dano)), ('Disp', real(disp)), ('Rec', real(rec)),
                     ('Crit', real(crit)), ('Area', real(area)), ('Alc', real(alc)), ('Vel', real(vel)), ('Tipo', 6)]:
        bloque += f'    set Arm_{campo}[{w}] = {v}\n'
cambia('''    // v24q: misiles (armas 0-5) con la mitad de intervalo.
''', bloque + '''    // v24q: misiles (armas 0-5) con la mitad de intervalo. v24r: también el T7 (6).
''')
cambia('''    set Arm_Int[5] = Arm_Int[5] * 0.5
endfunction''', '''    set Arm_Int[5] = Arm_Int[5] * 0.5
    set Arm_Int[6] = Arm_Int[6] * 0.5
endfunction''')
# Sonido del T7 = el del T6 (cuerpo a cuerpo no tiene).
son = ''
for c in (0, 1, 2, 3, 4, 6):
    m = re.search(r'    set Son_Arma\[' + str(c * 7 + 5) + r'\] = ("[^"\n]*")\n', src)
    assert m, c
    son += f'    set Son_Arma[{c * 7 + 6}] = {m.group(1)}\n'
cambia('''    set Son_Trueno[3] = ''', son + '''    set Son_Trueno[3] = ''')

# 4. Topes de tier.
en_funcion('ArmC_Des', 'set t = IMinBJ(6, Arm_Tier[p * 7 + e] + 1)', 'set t = IMinBJ(7, Arm_Tier[p * 7 + e] + 1)')
en_funcion('ArmC_Cartas', 'elseif t < 6 and Ronda_Pasadas() >= Arm_Req(t + 1) then',
           'elseif t < 7 and Ronda_Pasadas() >= Arm_Req(t + 1) then')
en_funcion('Arm_AlDia', 'exitwhen t >= 6 or Ronda_Pasadas() < Arm_Req(t + 1)', 'exitwhen t >= 7 or Ronda_Pasadas() < Arm_Req(t + 1)')
en_funcion('HerC_AbrirA', 'if t >= 6 or Ronda_Pasadas() < Arm_Req(t + 1) or (t < 5',
           'if t >= 7 or Ronda_Pasadas() < Arm_Req(t + 1) or (t < 5')
en_funcion('Cua_Hacer', '(x == 86 and (Arm_Tier[p * 7 + Her_Tipo[k]] >= 6 or',
           '(x == 86 and (Arm_Tier[p * 7 + Her_Tipo[k]] >= 7 or')
en_funcion('ArmC_Subir', 'if e < 0 or e > 6 or t > 6 then', 'if e < 0 or e > 6 or t > 7 then')

# 5. Colores y modelos.
en_funcion('Arm_ColorTier', '''    elseif t == 5 then
        return "Purple"
    endif''', '''    elseif t == 5 then
        return "Purple"
    elseif t == 6 then
        return "Orange"
    endif''')
en_funcion('Arm_TierTexto', '''    elseif t == 6 then
        return "|cfffd0006T6|r"
    endif''', '''    elseif t == 6 then
        return "|cfffd7a00T6|r"
    elseif t == 7 then
        return "|cfffd0006T7|r"
    endif''')
en_funcion('Arm_Bala', '''        set Arm_BalaModelo = "war3mapImported\\\\InterceptorShell" + I2S(t) + ".mdx"
''', '''        set Arm_BalaModelo = "war3mapImported\\\\InterceptorShell" + I2S(t) + ".mdx"
        // v24r: T6 naranja (InterceptorShellNaranja); T7 con la roja de antes.
        if t == 6 then
            set Arm_BalaModelo = "war3mapImported\\\\InterceptorShellNaranja.mdx"
        elseif t >= 7 then
            set Arm_BalaModelo = "war3mapImported\\\\InterceptorShell6.mdx"
        endif
''')
en_funcion('Mut_TierRGB', '''    elseif n >= 6 then
        set Her_R = 253
        set Her_G = 30
        set Her_B = 30
    endif''', '''    elseif n == 6 then
        set Her_R = 253
        set Her_G = 122
        set Her_B = 0
    elseif n >= 7 then
        set Her_R = 253
        set Her_G = 30
        set Her_B = 30
    endif''')
en_funcion('Mut_TierCol', '''    elseif n >= 6 then
        return "|cfffd1e1e"''', '''    elseif n == 6 then
        return "|cfffd7a00"
    elseif n >= 7 then
        return "|cfffd1e1e"''')

# 6. Mutaciones a 7 niveles.
en_funcion('Mut_Val', '''    elseif n >= 6 then
        return 7
    endif''', '''    elseif n >= 7 then
        return 9
    elseif n == 6 then
        return 7
    endif''')
en_funcion('Mut_Subir', 'if Mut_Nivel[x] < 6 then', 'if Mut_Nivel[x] < 7 then')
en_funcion('Car_MutLibre', 'exitwhen Mut_Nivel[e] < 6 or t >= 40', 'exitwhen Mut_Nivel[e] < 7 or t >= 40')
en_funcion('Cua_Libres', 'local integer m = 6\n', 'local integer m = 7\n')
en_funcion('Cua_Libres', 'set Mut_Tope = IMinBJ(6, m + 1)', 'set Mut_Tope = IMinBJ(7, m + 1)')
en_funcion('Cua_Libres', 'exitwhen n >= Cua_NE or Mut_Tope >= 6', 'exitwhen n >= Cua_NE or Mut_Tope >= 7')
en_funcion('Mut_NivTxt', '"/6|r"', '"/7|r"', 2)
en_funcion('Mut_NivTxt', '''    elseif Mut_Nivel[x] >= 6 then
        return "|n|cffffcc00Nivel máximo (6/6)|r"''', '''    elseif Mut_Nivel[x] >= 7 then
        return "|n|cffffcc00Nivel máximo (7/7)|r"''')
en_funcion('Mut_Parte', '''    elseif v == 6 then
        return "séptimo"
    endif
    return "noveno"''', '''    elseif v == 6 then
        return "séptimo"
    elseif v == 7 then
        return "octavo"
    elseif v == 8 then
        return "noveno"
    endif
    return "décimo"''')

# Comprobación: no queda índice de arma por 6.
for resto in re.findall(r'[^\n]*\b(?:[cekw]|Shop_Cat\[p\]|Arm_Cat\[p\]) \* 6 \+[^\n]*', src):
    raise SystemExit('índice por 6 sin cambiar: ' + resto.strip())

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24r: 7 tiers, armas', len(T7), 'T7')
