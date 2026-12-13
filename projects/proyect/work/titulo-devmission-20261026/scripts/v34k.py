#!/usr/bin/env python3
"""v34k (08/12/2026), sobre v34j (y v34j-8), con el vídeo de Leon recording_2026-12-08_00.51.35:
- El sonido de cada aparición sonaba a saltos (StopSound + StartSound sobre el mismo sonido antes de acabar se salta
  golpes): ahora 4 copias que se turnan (Men_ApS, Men_ApSonidos), uno por aparición como el vídeo original.
- Sólo 4 de los 12 hexágonos llegaron a su icono: cambiar la piel de la misma pieza dos veces en 0,11 s (orden
  «grabtree» de UserInterface_ApplySkin) no es fiable. Ahora cada hexágono es su icono desde que se crea (oculto),
  con una pieza blanca delante (Men_Blanco, 'XMbl' a 399); la aparición sólo muestra y oculta (Title_Show).
- Fuera los huecos grises: los hexágonos salen de la nada (blanco y luego icono).
- Escenario superado: el icono normal con un velo gris semitransparente delante (Men_Gris, 'XMgr' MenHexHecho.blp a
  398), en lugar del icono gris oscuro (MenHexG).
Uso: v34k.py ENTRADA_V34J.j SALIDA.j [--prueba8]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34j:' in src and 'v34k:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''    sound Men_ApSnd = null
''', '''    sound Men_ApSnd = null
    // v34k: piezas blanca y de velo por hexágono, y 4 sonidos que se turnan.
    unit array Men_Blanco
    unit array Men_Gris
    sound array Men_ApS
    integer Men_ApI = 0
''')

SON = '''    if Men_ApSnd == null then
        set Men_ApSnd = CreateSound("war3mapImported\\\\MenAparece.wav", false, false, false, 10, 10, "DefaultEAXON")
        call SetSoundDuration(Men_ApSnd, 84)
        call SetSoundChannel(Men_ApSnd, 0)
        call SetSoundVolume(Men_ApSnd, 110)
    endif
'''
cambia(SON, '''    call Men_ApSonidos()
''', 2)

cambia('''// v34j: tras el último escenario: destello blanco''', '''// v34k: 4 copias del sonido de aparición (se turnan: reiniciar una que suena se salta golpes).
function Men_ApSonidos takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 3
        if Men_ApS[i] == null then
            set Men_ApS[i] = CreateSound("war3mapImported\\\\MenAparece.wav", false, false, false, 10, 10, "DefaultEAXON")
            call SetSoundDuration(Men_ApS[i], 84)
            call SetSoundChannel(Men_ApS[i], 0)
            call SetSoundVolume(Men_ApS[i], 110)
        endif
        set i = i + 1
    endloop
endfunction

// v34j: tras el último escenario: destello blanco''')

# Men_ApSonidos debe ir antes de Sel_Abrir (que la llama): Men_ApFin ya va antes, se comprueba abajo.

cambia('''        set i = Men_ApOrd[n / 3]
        call Title_Skin(Men_Hex[i], 'XMbl')
        set Men_ApT[i] = n + 4
        call StopSound(Men_ApSnd, false, false)
        call StartSound(Men_ApSnd)
    endif
    set i = 0
    loop
        exitwhen i > 11
        if Men_ApT[i] == n then
            call Title_Skin(Men_Hex[i], Men_ApK[i])
        endif
''', '''        set i = Men_ApOrd[n / 3]
        // v34k: se muestra la pieza blanca (sin cambiar pieles) y suena la siguiente copia del sonido.
        call Title_Show(Men_Blanco[i], true)
        set Men_ApT[i] = n + 4
        call StartSound(Men_ApS[Men_ApI])
        set Men_ApI = ModuloInteger(Men_ApI + 1, 4)
    endif
    set i = 0
    loop
        exitwhen i > 11
        if Men_ApT[i] == n then
            call Title_Show(Men_Blanco[i], false)
            call Title_Show(Men_Hex[i], true)
            if Men_Gris[i] != null then
                call Title_Show(Men_Gris[i], true)
            endif
        endif
''')
cambia('''        set k = Men_Piel[i]
        if Men_Jugado[Men_Esc[i]] or Men_Hechos >= 12 then
            set k = Men_PielG[i]
        endif
        // v34j: empiezan como huecos oscuros; Men_ApTic les pone el blanco y luego su icono (Men_ApK).
        set Men_ApK[i] = k
        set Men_ApT[i] = -100
        set Men_ApOrd[i] = i
        set Men_Hex[i] = Title_Pic('uidb', Men_PX[i], Men_PY[i], 170., 170., 400., 'XMva')
        call Sel_Mover(Men_Hex[i], Men_PX[i], Men_PY[i], 400.)
''', '''        // v34k: el icono desde el principio (oculto), la pieza blanca delante y, si ya se superó, el velo gris
        // semitransparente (antes el icono gris MenHexG). Sin huecos: todo sale con la aparición (Men_ApTic).
        set Men_ApT[i] = -100
        set Men_ApOrd[i] = i
        set Men_Hex[i] = Title_Pic('uidb', Men_PX[i], Men_PY[i], 170., 170., 400., Men_Piel[i])
        call Sel_Mover(Men_Hex[i], Men_PX[i], Men_PY[i], 400.)
        call Title_Show(Men_Hex[i], false)
        set Men_Blanco[i] = Title_Pic('uidb', Men_PX[i], Men_PY[i], 170., 170., 399., 'XMbl')
        call Sel_Mover(Men_Blanco[i], Men_PX[i], Men_PY[i], 399.)
        call Title_Show(Men_Blanco[i], false)
        set Men_Gris[i] = null
        if Men_Jugado[Men_Esc[i]] or Men_Hechos >= 12 then
            set Men_Gris[i] = Title_Pic('uidb', Men_PX[i], Men_PY[i], 170., 170., 398., 'XMgr')
            call Sel_Mover(Men_Gris[i], Men_PX[i], Men_PY[i], 398.)
            call Title_Show(Men_Gris[i], false)
        endif
''')
cambia('''        call Men_Quitar(Men_Hex[i])
        set Men_Hex[i] = null
''', '''        call Men_Quitar(Men_Hex[i])
        set Men_Hex[i] = null
        // v34k: también la pieza blanca y el velo.
        call Men_Quitar(Men_Blanco[i])
        call Men_Quitar(Men_Gris[i])
        set Men_Blanco[i] = null
        set Men_Gris[i] = null
''')
cambia('''        call Title_Show(Men_Hex[i], false)
        set i = i + 1
''', '''        call Title_Show(Men_Hex[i], false)
        // v34k: el velo de superado se oculta con su icono (la pieza blanca ya está oculta).
        if Men_Gris[i] != null then
            call Title_Show(Men_Gris[i], false)
        endif
        set i = i + 1
''')

a = src.index('function Men_ApSonidos takes')
assert a < src.index('function Men_Mostrar takes') and a < src.index('function Sel_Abrir takes')
assert 'Men_ApSnd)' not in src and 'Title_Skin(Men_Hex' not in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34k%s: hecho' % ('-8' if prueba8 else ''))
