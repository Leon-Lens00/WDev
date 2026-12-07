"""v33b (06/12/2026), sobre v33a. Leon: «colocando la unidad como efecto especial ya se puede usar la del mismo y no
crear otro». La presentación usa directamente el id del jefe ('zj' r k) y el modelo de esa unidad; fuera las 140
unidades de presentación 'yp' (objetos_v33b.py) y su precarga.

Uso: v33b.py J_ENTRADA J_SALIDA
"""
import re
import sys
from pathlib import Path

J_IN, J_OUT = sys.argv[1:3]
src = Path(J_IN).read_text(encoding='latin-1')


def u8(t):
    return t.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = u8(viejo), u8(nuevo)
    assert src.count(viejo) == n, (src.count(viejo), viejo[:80])
    src = src.replace(viejo, nuevo)


# Tabla por id del jefe.
n0 = src.count("call SaveStr(JefePres_MdlHT, 'yp")
assert n0 == 140, n0
src = src.replace("call SaveStr(JefePres_MdlHT, 'yp", "call SaveStr(JefePres_MdlHT, 'zj")
cambia("// v33a: modelo del jefe de la pieza de presentación id ('yp' r k): el de su unidad 'zj' r k (w3u).",
       "// v33a: modelo de la unidad del jefe id ('zj' r k, w3u). v33b: por el id del jefe, sin piezas 'yp'.")
cambia("""    // v23j: modelo y nombre del jefe de la raza ('yp' r k, 'YN' r k).
    local integer id = 'yp00' + Raza_Off(JefePres_Raza) + JefePres_N - 1""",
       """    // v23j: modelo y nombre del jefe de la raza ('yp' r k, 'YN' r k).
    // v33b: el id del jefe ('zj' r k); su modelo va como efecto (JefePres_Efecto).
    local integer id = 'zj00' + Raza_Off(JefePres_Raza) + JefePres_N - 1""")
cambia("""        set id = 'yp00' + Raza_Off(JefePres_Raza) + kk
        // v33a: el jefe se presenta como efecto""", """        set id = 'zj00' + Raza_Off(JefePres_Raza) + kk
        // v33a: el jefe se presenta como efecto""")
cambia("""            call RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'yp00' + Raza_Off(Raza) + i, x, y, 0.))
""", """            // v33b: sin las piezas 'yp' (el jefe de la presentación es su propio modelo como efecto).
""")
assert not re.search(r"'yp[0-9A-Z]{2}'", src), re.findall(r".*'yp[0-9A-Z]{2}'.*", src)[:3]
Path(J_OUT).write_text(src, encoding='latin-1')
print('v33b ok: presentación por id del jefe, sin piezas yp')
