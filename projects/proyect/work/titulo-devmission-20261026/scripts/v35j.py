#!/usr/bin/env python3
"""v35j (09/12/2026), sobre v35i (y v35i-8, v35i-pistas). Leon: en v35i ya funcionan los clics; «hay que mover más a la
derecha, demos una animación a la cámara, que no sea instantáneo, ajusta los iconos y otros que están en gris».
- Tnd_OFF 1600 -> 2000: el terreno igual al del menú llega hasta X 5888 (w3e), y la tienda ocupa ±220 alrededor de
  3600 + Tnd_OFF.
- Cámara: el desplazamiento va de un lado a otro en 0,5 s con curva suave (25 pasos de 0,02 s). El reloj es común y
  corre para todos; los valores de la animación son locales y sólo mueven la cámara de cada uno.
- Iconos de la tienda otra vez 'utI0' (TndIcono, opaco, como en v34y-v35d): con 'uidb' se veían grises. En v35e se
  cambiaron por si se quedaban el clic, y no era eso.
Uso: v35j.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35i:' in src and 'v35j' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('real Tnd_OFF = 1600.\n', 'real Tnd_OFF = 2000.\n'
  '// v35j: animación de la cámara (valores locales de cada jugador; el reloj es común).\n'
  'timer Tnd_CamT = null\nreal Tnd_CamX = 0.\nreal Tnd_CamDe = 0.\nreal Tnd_CamA = 0.\ninteger Tnd_CamN = 25\n')
r('            set Tnd_OFF = 1600.\n', '            set Tnd_OFF = 2000.\n')
r('''function Tnd_Abrir takes integer p, boolean on returns nothing
    // v35i: la cámara de ese jugador se va a la tienda (a la derecha) o vuelve al menú.
    if GetLocalPlayer() == Player(p) then
        if on then
            call SetCameraTargetController(Sel_Ancla, Tnd_OFF, 0., false)
        else
            call SetCameraTargetController(Sel_Ancla, 0., 0., false)
        endif
    endif
''', '''// v35j: un paso de la animación de la cámara (curva suave en 25 pasos de 0,02 s).
function Tnd_CamTic takes nothing returns nothing
    local real t
    if not Men_On or Tnd_CamN >= 25 then
        return
    endif
    set Tnd_CamN = Tnd_CamN + 1
    set t = Tnd_CamN / 25.
    set Tnd_CamX = Tnd_CamDe + (Tnd_CamA - Tnd_CamDe) * t * t * (3. - 2. * t)
    call SetCameraTargetController(Sel_Ancla, Tnd_CamX, 0., false)
endfunction

function Tnd_Abrir takes integer p, boolean on returns nothing
    // v35i: la cámara de ese jugador se va a la tienda (a la derecha) o vuelve al menú.
    // v35j: con animación; el reloj es común, el destino sólo cambia para ese jugador.
    if Tnd_CamT == null then
        set Tnd_CamT = CreateTimer()
        call TimerStart(Tnd_CamT, 0.02, true, function Tnd_CamTic)
    endif
    if GetLocalPlayer() == Player(p) then
        set Tnd_CamDe = Tnd_CamX
        set Tnd_CamN = 0
        if on then
            set Tnd_CamA = Tnd_OFF
        else
            set Tnd_CamA = 0.
        endif
    endif
''')
r('''            if GetLocalPlayer() == Player(i) then
                call SetCameraTargetController(Sel_Ancla, 0., 0., false)
            endif
''', '''            if GetLocalPlayer() == Player(i) then
                call SetCameraTargetController(Sel_Ancla, 0., 0., false)
                set Tnd_CamX = 0.
                set Tnd_CamA = 0.
                set Tnd_CamN = 25
            endif
''')
r("    local unit u = Title_Pic('uidb', px, py, w, w, 200., tex)\n",
  "    // v35j: otra vez 'utI0' (opaco); con 'uidb' se veían grises.\n"
  "    local unit u = Title_Pic('utI0', px, py, w, w, 200., tex)\n")
a = ' v35i: tienda a la derecha del menú.'
r(a, a + ' v35j: 2000 a la derecha, cámara animada, iconos opacos.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35j: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
