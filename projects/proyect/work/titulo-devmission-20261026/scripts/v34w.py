#!/usr/bin/env python3
"""v34w (09/12/2026), sobre v34v (y v34v-8). Fase 2 de docs/planes/devmission-tienda-niveles.md. Leon: «creala su
interfaz de tienda ahora, como dije iria en la esquina baja a la derecha, hace falta calibrar la R, la R tendria solo
4 niveles ... ahora ya es definitiva, y debe costar 50 de mana ... con los niveles bajaria su CD hasta minimo 45».
- Interfaz de la tienda en el menú de escenarios (scripts/tienda_ui_v34w.j, modelos de scripts/tienda_v34w.py):
  botón abajo a la derecha; cuadro izquierdo con los iconos por secciones; cuadro derecho con el elegido, su nivel, lo
  que da el siguiente, el precio y comprar. Cada jugador la suya. Menú de 60 s (antes 30).
- R con 4 niveles (sin forma cargada): recarga 90/75/60/45 s y 50 de maná en el objeto (objetos_v34w.py); el nivel
  del botón sigue al comprado (Tnd_RNivel en Tec_Recalc).
- Bloque de la tienda de v34v sustituido por scripts/tienda_v34w.j (técnicas del personaje elegido en el primer menú,
  avisos de chat sólo desde los comandos).
Uso: v34w.py ENTRADA_V34V.j SALIDA.j
"""
import re
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent
src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34v:' in src and 'v34w:' not in src
assert len(sys.argv) == 3
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'\n( *)function ' + nombre + r' takes [^\n]*\n.*?\n\1endfunction\n', src, re.S)
    assert m and len(re.findall(r'\n *function ' + nombre + ' takes', src)) == 1, nombre
    return m.group(0)[1:]


def ed(nombre, pares):
    global src
    f = funcion(nombre)
    f2 = f
    for viejo, nuevo in pares:
        assert f2.count(U(viejo)) == 1, (nombre, f2.count(U(viejo)), viejo[:80])
        f2 = f2.replace(U(viejo), U(nuevo))
    assert src.count(f) == 1
    src = src.replace(f, f2)


def antes_de(nombre, nuevo):
    global src
    f = funcion(nombre)
    assert src.count('\n' + f) == 1
    src = src.replace('\n' + f, '\n' + U(nuevo) + f)


# --- globales ---
cambia('real array Raf_F\n', '''real array Raf_F
// v34w: interfaz de la tienda (scripts/tienda_ui_v34w.j).
boolean Tnd_Calla = false
integer array Tnd_TexF
integer array Tnd_Fila
real array Tnd_PX
real array Tnd_PY
integer array Tnd_Sel
boolean array Tnd_Ab
boolean array Tnd_TrHecho
unit array Tnd_Panel
unit array Tnd_Marca
unit array Tnd_Grande
unit array Tnd_Ico
unit Tnd_Boton = null
texttag array Tnd_Tx
string array Tnd_S
string array Tnd_Lin
real array Tnd_SZ
real array Tnd_TX
real array Tnd_TZ
integer Tnd_NLin = 0
hashtable Tnd_HT = null
trigger Tnd_HitT = null
''')

# --- bloque de la tienda de v34v -> v34w ---
ini = src.index(U('// v34v: tienda (fase 1, sin interfaz).'))
fin = src.index(U('    set Tnd_Max[10] = 4\n    set Tnd_Max[13] = 3\nendfunction\n'), ini)
fin = src.index('endfunction\n', fin) + len('endfunction\n')
assert src.count(U('// v34v: tienda (fase 1, sin interfaz).')) == 1
src = src[:ini] + U((DIR / 'tienda_v34w.j').read_text(encoding='utf-8')).rstrip('\n') + '\n' + src[fin:]

# --- R: el nivel del botón sigue al comprado ---
antes_de('Tec_Recalc', '''// v34w: la R tiene 4 niveles en el objeto (recarga 90/75/60/45 s): el botón, al nivel comprado.
function Tnd_RPon takes unit u, integer a, integer n returns nothing
    if u != null and GetUnitAbilityLevel(u, a) > 0 then
        call SetUnitAbilityLevel(u, a, n)
    endif
endfunction

function Tnd_RNivel takes integer p returns nothing
    local integer n = IMinBJ(4, IMaxBJ(1, Tnd_Niv[p * 16 + 3]))
    local unit c = Game_Ctrl[p]
    call Tnd_RPon(c, 'ATb4', n)
    call Tnd_RPon(c, 'ACb4', n)
    call Tnd_RPon(c, 'AIq4', n)
    call Tnd_RPon(c, 'AFq4', n)
    call Tnd_RPon(c, 'AVq4', n)
    call Tnd_RPon(c, 'ASq4', n)
    call Tnd_RPon(c, 'ALq4', n)
    call Tnd_RPon(c, 'AYq4', n)
    call Tnd_RPon(c, 'AKq4', n)
    set c = null
endfunction

''')
ed('Tec_Recalc', [('    call Tec_Aplicar(p)\nendfunction', '    call Tec_Aplicar(p)\n    call Tnd_RNivel(p)\nendfunction')])

# --- interfaz (después de Sel_*, antes del menú) ---
antes_de('Men_Anfitrion', (DIR / 'tienda_ui_v34w.j').read_text(encoding='utf-8'))

# --- menú: 60 s, tienda al poder elegir, cerrada al elegir, fuera al terminar ---
ed('Men_Mostrar', [('    set Men_Seg = 30\n', '    // v34w: 60 s (con la tienda).\n    set Men_Seg = 60\n')])
ed('Men_ApFin', [('    set Men_On = true\n', '    set Men_On = true\n    // v34w: botón de la tienda.\n    call Tnd_MenuIni()\n')])
ed('Men_Elegir', [('    set Men_On = false\n', '    set Men_On = false\n    // v34w: tiendas cerradas.\n    call Tnd_MenuCerrar()\n')])
ed('Men_Fin', [('    call DestroyTimer(GetExpiredTimer())\n', '    call DestroyTimer(GetExpiredTimer())\n    // v34w: fuera la tienda.\n    call Tnd_MenuFin()\n')])
# Con la tienda abierta, el anfitrión no señala ni elige escenario (sus placas quedan detrás).
ed('Men_Encima', [('    if not Men_On or Men_Enc == c then\n', '    if not Men_On or Men_Enc == c or Tnd_Ab[Men_Host] then\n')])
ed('Men_Clic', [('    if not Men_On then\n', '    if not Men_On or Tnd_Ab[Men_Host] then\n')])

cambia('v34u: R normal corta. v34v: niveles por tienda.',
       'v34u: R normal corta. v34v: niveles por tienda. v34w: tienda en el menú de escenarios; R con 4 niveles.')
assert 'v34w:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34w: cambio de bytes', len(src) - len(Path(sys.argv[1]).read_bytes()))
