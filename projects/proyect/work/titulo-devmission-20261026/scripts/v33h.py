"""v33h (07/12/2026), sobre v33g. Aviso de depuración pedido por Leon: cuando una pieza de la interfaz toca el límite del
mapa (y v33g la oculta), sale en rojo «Tocando el límite» durante 10 s al jugador de esa cámara; como mucho una vez
cada 10 s por jugador. Va en todas las variantes (es algo que no debería pasar una vez ajustado el terreno).
UI_CamP[cam] es id del jugador + 1 (0 = cámara sin jugador: no avisa).

Uso: v33h.py J_ENTRADA J_SALIDA
"""
import sys
from pathlib import Path

J_IN, J_OUT = sys.argv[1:3]
src = Path(J_IN).read_text(encoding='latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = viejo.encode('utf-8').decode('latin-1'), nuevo.encode('utf-8').decode('latin-1')
    assert src.count(viejo) == n, (src.count(viejo), viejo[:80])
    src = src.replace(viejo, nuevo)


cambia('\nboolean UI_Fuera = false\n', '\nboolean UI_Fuera = false\n// v33h: último aviso «Tocando el límite» por jugador.\nreal array UI_LimT\n')
cambia('''        function s__Camera_win2World takes integer this,real X,real Y,real Range returns integer''',
       '''// v33h: aviso de depuración en rojo, 10 s, como mucho cada 10 s por jugador.
function UI_Limite takes integer cam returns nothing
    local integer p = UI_CamP[cam] - 1
    local real t = TimerGetElapsed(s__RapidPair_clock)
    if p < 0 or p > 11 then
        return
    endif
    if UI_LimT[p] > 0. and t - UI_LimT[p] < 10. then
        return
    endif
    set UI_LimT[p] = t + 0.01
    call DisplayTimedTextToPlayer(Player(p), 0., 0., 10., "|cffff2020Tocando el límite|r")
endfunction

        function s__Camera_win2World takes integer this,real X,real Y,real Range returns integer''')
cambia('''                // v33g: limitado al borde: el punto sube fuera de la vista (imágenes, botones, diálogo).
''', '''                // v33g: limitado al borde: el punto sube fuera de la vista (imágenes, botones, diálogo).
                call UI_Limite(this)
''')
cambia('''        // v33g: limitado al borde: fuera de la vista hasta que quepa.
''', '''        // v33g: limitado al borde: fuera de la vista hasta que quepa.
        call UI_Limite(cam)
''')
cambia('''    if UI_Fuera then
        // v33g: limitada al borde: fuera de la vista hasta que quepa.
''', '''    if UI_Fuera then
        // v33g: limitada al borde: fuera de la vista hasta que quepa.
        call UI_Limite(cam)
''')
cambia('''            if UI_Fuera then
                // v33g: limitada al borde: fuera de la vista hasta que quepa.
''', '''            if UI_Fuera then
                // v33g: limitada al borde: fuera de la vista hasta que quepa.
                call UI_Limite(UIP_Cam[k])
''')
Path(J_OUT).write_text(src, encoding='latin-1')
print('v33h ok: aviso «Tocando el límite»')
