#!/usr/bin/env python3
"""v31i (04/12/2026), sobre v31h: diálogos al día con los jefes actuales y sin contradicciones entre la llegada y la
charla tras los jefes.
- Llegada (juego 1, Ciudadela): el «grandote de la montaña» pasa a ser el zombi Peruano (v30h) y la respuesta de
  Invoker se ajusta. Las páginas se regeneran con story.mjs desde dialogo_v31i/guion_v31i.py; el tramo que cambia se
  toma de comparar v30g con v30g rehecho con esas páginas, y se sustituye en v31h (está una sola vez, sin tocar).
- Charlas tras los jefes (Chr_Guion, de v30d): Ciudadela w3 con el Peruano zombi; Gold Port w1 «probar» la natilla;
  Village Protectors w1 Shinigami sin repetir la frase de la llegada; Caribe w3 el mapa del transporte (Zandalar, y
  antes la base); base militar w3 el campo del oeste (no «al norte»); campo w3 Yetix ya sabía de su copia y Cairne
  habla del campo; templo w3 sin repetir el «es el comienzo» del epílogo.
Uso: v31i.py V31H.j SALIDA.j V30G.j V30G_REHECHO.j V30D.py"""
import ast
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes()
assert b'v31h:' in src and b'v31i:' not in src and b'Lan_Reg' not in src
a = Path(sys.argv[3]).read_bytes().split(b'\n')
b = Path(sys.argv[4]).read_bytes().split(b'\n')
i = 0
while a[i] == b[i]:
    i += 1
j = 1
while a[-j] == b[-j]:
    j += 1
viejo = b'\n'.join(a[i:len(a) - j + 1])
nuevo = b'\n'.join(b[i:len(b) - j + 1])
assert src.count(viejo) == 1
src = src.replace(viejo, nuevo).decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')

# Charlas de v30d con los cambios.
v30d = Path(sys.argv[5]).read_text('utf-8')
ns = {}
exec(v30d[v30d.index('NOM = ['):v30d.index('ANCHO, FILAS')], ns)
exec(v30d[v30d.index('ANCHO, FILAS'):v30d.index('ramas = []')], ns)
CH, renglones, jstr, mascara = ns['CHARLAS'], ns['renglones'], ns['jstr'], ns['mascara']
TA, CA, IV, FX, IN, SO, LO, YE, SH = range(9)
CAMBIOS = [
    (1, 2, 0, CA, 'Maxmaso era el líder y el Peruano, su fuerza. Sin ellos, la Ciudadela queda libre de Evo.'),
    (1, 2, 1, LO, 'Ese Peruano ya no tenía pulso y aun así seguía bailando. Evo no deja descansar ni a los muertos.'),
    (2, 0, 1, IV, 'Y aun así cayeron. La gente de este puerto era buena antes de probar la natilla.'),
    (3, 0, 0, SH, 'Dos demonios menos y ni un alma que recoger. Trabajo limpio, aunque aburrido.'),
    (6, 2, 2, CA, 'El mapa del transporte marca Zandalar, pero antes hay una base de los Militares al otro lado del mar.'),
    (4, 2, 2, CA, 'Base recuperada. Ahora, al campo del oeste: algo grazna ahí fuera y quiere estos tanques.'),
    (5, 2, 0, YE, 'Adiós, Yetix falso. EVO me copió la cara, pero no el carácter. ¡Y el Emperador dándole órdenes!'),
    (5, 2, 2, CA, 'El campo queda libre y los tanques son nuestros. Ahora, Zandalar: la selva nos espera.'),
    (8, 2, 2, CA, 'El ritual se rompe. Al altar, rápido, antes de que la grieta decida por nosotros.'),
]
for esc, w, k, c, t in CAMBIOS:
    assert CH[esc][w][k][0] == c, (esc, w, k)
    CH[esc][w][k] = (c, t)
ramas = []
for esc in range(9):
    for w in range(3):
        cuerpo = []
        for n, (c, t) in enumerate(CH[esc][w]):
            cuerpo.append(f'        set Chr_C[{n}] = {c}\n')
            for k, f in enumerate(renglones(t)):
                cuerpo.append(f'        set Chr_F[{n * 4 + k}] = {jstr(f)}\n')
                cuerpo.append(f'        set Chr_M[{n * 4 + k}] = {jstr(mascara(f))}\n')
        ramas.append((esc * 3 + w, ''.join(cuerpo)))
guion = '// v30d: las 27 charlas (escenario * 3 + wave - 1); 3 frases de 4 renglones de 40 (charla_v30d / v30d.py).\n'
guion += '// v31i: frases al día con los jefes actuales y la llegada (v31i.py).\n'
guion += 'function Chr_Guion takes integer g returns nothing\n'
for n, (g, cuerpo) in enumerate(ramas):
    guion += f'    {"if" if n == 0 else "elseif"} g == {g} then\n' + cuerpo
guion += '    endif\nendfunction\n'
ini = src.index('// v30d: las 27 charlas')
fin = src.index('endfunction\n', src.index('function Chr_Guion takes')) + len('endfunction\n')
assert src.count('function Chr_Guion takes') == 1
src = src[:ini] + guion.encode('utf-8').decode('latin-1') + src[fin:]
src = src.replace('globals\n', 'globals\n// v31i: diálogos al día (llegada de la Ciudadela y charlas tras los jefes).\n', 1)
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31i listo')
