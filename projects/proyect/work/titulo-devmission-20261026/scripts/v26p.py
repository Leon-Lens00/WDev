#!/usr/bin/env python3
"""v26p (27/11/2026), sobre v26o: modo de juego en la selección, cuadros fuera antes del fundido, músicas de los 9 mapas,
Heat Capacity en el diálogo de llegada y "Tus mejoras" sin las que están al máximo.

Leon (27/11/2026):
- "en la intro de seleccion junto al logo en su debajo pondras, Modo de Juego: Viaje-Rush Mode": un rótulo bajo el
  título "Selección de héroe" (Hero_Bg[6], placa DT2U como "Tiempo de selección").
- "al terminar la seleccion lo quitaras rapidamente los cuadros que rodean los iconos de selecion y demas ya que se ve
  por fade": Esc_Saltar oculta celdas, marcos, iconos, retrato y brillos antes del fundido a negro (antes seguían
  hasta Title_Exit, ya en negro).
- Músicas (Rush): "las canciones suben una tanda"; mapa 1 After The Fire y Vital Burner (11, 12); mapas 2-6 los temas
  1-10 de siempre; mapa 7 Survive y Evolution (13, 14); mapa 8 Super Survivor instrumental y Super Survivor (15, 16);
  mapa 9 sólo Challengers (17) las 10 tandas. El mapa es su posición en el viaje 0 1 2 3 6 4 5 7 8 (por Esc_Elegido, así
  la -prueba que entra en la selva oye la del mapa 8). Mismo tono (1,07), bucle y volumen (84); los mp3 a la misma
  sonoridad que los demás (musica_v26p.py).
- "cuando empieza el dialogo de los personajes sonara, Heat Capacity, que se detendra al terminar el dialogo": Dlg_Tema
  (DialogoTema.mp3) en Dlg_Abrir, salvo el epílogo; Dlg_Fin lo para y READY arranca el tema de la oleada.
- "cuando las mejoras llegan a su nivel maximo ya no se mostraran en la tienda como recordatorio al seleccionar la
  ultima pull de mejoras": la pantalla "Tus mejoras (4/4)" (la que sale al usar la última) deja fuera las mejoras del
  héroe en nivel 7, las armas en T7 y las técnicas en nivel/tier 7.
Variantes: --jugadores (Leon: "subir las vidas a 35", sólo para la prueba con jugadores reales) y --lan (registro de
la -prueba con un archivo por jugador: lat/v26p-lan-j<id>.txt).
Uso: v26p.py ENTRADA_V26O.j SALIDA.j [--jugadores | --lan]
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
prueba = 'function Reg takes string s returns nothing' in src
opcion = sys.argv[3] if len(sys.argv) > 3 else ''
assert opcion in ('', '--jugadores', '--lan')
assert not (opcion == '--lan' and not prueba) and not (opcion == '--jugadores' and prueba)


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def degradado(texto):
    """Como los rótulos de la selección: 96cdff en los bordes, casi blanco en el centro; los espacios sin color."""
    letras = [i for i, c in enumerate(texto) if c != ' ']
    n = len(letras)
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    out = []
    for i, c in enumerate(texto):
        if c == ' ':
            out.append(' ')
            continue
        k = letras.index(i)
        f = 1 - abs(2 * k / (n - 1) - 1)
        col = ''.join(f'{round(x + (y - x) * f):02x}' for x, y in zip(a, b))
        out.append(f'|cff{col}{c}|r')
    return ''.join(out)


# ---------- 1. Rótulo del modo bajo el título de la selección ----------
MODO = 'Modo de Juego: Viaje-Rush Mode'
ancho = round(233.6 / len('Tiempo de selección') * len(MODO), 1)
cambia('''    call Tx_Bind(Hero_Bg[4], "|cff96cdffL|r|cffb7ddffo|r|cffd9edffc|r|cfffafdffk|r |cffb7ddffi|r|cff96cdffn|r", 0.036, 120.9, 2.0, 101.0)
    set i = 0
''', f'''    call Tx_Bind(Hero_Bg[4], "|cff96cdffL|r|cffb7ddffo|r|cffd9edffc|r|cfffafdffk|r |cffb7ddffi|r|cff96cdffn|r", 0.036, 120.9, 2.0, 101.0)
    // v26p: el modo de juego bajo el título (Leon), en una placa como la de "Tiempo de selección".
    set Hero_Bg[6] = Title_Pic('uidb', 967, 128, 420, 32, 404, 'DT2U')
    call Tx_Bind(Hero_Bg[6], "{degradado(MODO)}", 0.024, {ancho}, 0.0, 0.0)
    call Title_Show(Hero_Bg[6], false)
    set i = 0
''')
# Se muestra con las demás (Hero_Show: i < 6 -> también la 6) y crece con los textos del título.
cambia('''    loop
        exitwhen i > 11
        set Hero_Choice[i] = -1
        set Hero_Locked[i] = false
        set Hero_LockHover[i] = false
        if i < 6 then
            call Title_Show(Hero_Bg[i], true)
''', '''    loop
        exitwhen i > 11
        set Hero_Choice[i] = -1
        set Hero_Locked[i] = false
        set Hero_LockHover[i] = false
        // v26p: también el rótulo del modo (6).
        if i < 7 then
            call Title_Show(Hero_Bg[i], true)
''')
cambia('    call Tx_Fade(Hero_Bg[4], f)\n', '    call Tx_Fade(Hero_Bg[4], f)\n    call Tx_Fade(Hero_Bg[6], f)\n')
cambia('    call Tx_Fade(Hero_Bg[4], 0)\n', '    call Tx_Fade(Hero_Bg[4], 0)\n    call Tx_Fade(Hero_Bg[6], 0)\n')

# ---------- 2. Cuadros de la selección fuera antes del fundido ----------
cambia('''        call Title_Show(Hero_Bg[i], false)
        set i = i + 1
    endloop
    call Esc_SinTablero()
    // v24q: fundido y al mapa, sin Pres_Begin.
''', '''        call Title_Show(Hero_Bg[i], false)
        // v26p: brillos de los huecos fuera ya (antes, en Title_Exit, con la pantalla en negro).
        call Title_Show(Hero_Glow[i], false)
        set i = i + 1
    endloop
    // v26p: celdas, marcos, iconos, retrato y resaltes fuera antes del fundido (Leon: "se ve por fade").
    call Hero_Pieces(false)
    call Hero_ClockShow(-1)
    call Esc_SinTablero()
    // v24q: fundido y al mapa, sin Pres_Begin.
''')

# ---------- 3. Músicas de los 9 mapas ----------
nuevos = ''.join(f'''    set Ronda_Tema[{i}] = CreateSound("war3mapImported\\\\OleadaTema{i}.mp3", true, false, false, 12700, 12700, "")
    call SetSoundPitch(Ronda_Tema[{i}], 1.07)
    call SetSoundChannel(Ronda_Tema[{i}], 0)
    call SetSoundVolume(Ronda_Tema[{i}], 84)
''' for i in range(11, 18))
cambia('''    call SetSoundVolume(Ronda_Tema[10], 84)
endfunction
''', '''    call SetSoundVolume(Ronda_Tema[10], 84)
    // v26p: temas nuevos (musica_v26p.py, misma sonoridad): 11-12 mapa 1, 13-14 mapa 7, 15-16 mapa 8, 17 mapa 9.
''' + nuevos + '''    // v26p: Heat Capacity, durante el diálogo de llegada de cada mapa.
    set Dlg_Tema = CreateSound("war3mapImported\\\\DialogoTema.mp3", true, false, false, 12700, 12700, "")
    call SetSoundPitch(Dlg_Tema, 1.07)
    call SetSoundChannel(Dlg_Tema, 0)
    call SetSoundVolume(Dlg_Tema, 84)
endfunction

// v26p Rush: tema por posición del mapa en el viaje (0 1 2 3 6 4 5 7 8) y mitad de la oleada (Rush_TemaB, tanda 6).
// Mapa 1: 11/12; mapas 2-6: los de siempre 1..10 (suben un mapa); 7: 13/14; 8: 15/16; 9: 17 todas las tandas.
function Ronda_TemaIndice takes nothing returns integer
    local integer m = Esc_Elegido + 1
    local integer b = 0
    if Rush_TemaB then
        set b = 1
    endif
    if Esc_Elegido == 6 then
        set m = 5
    elseif Esc_Elegido == 4 or Esc_Elegido == 5 then
        set m = Esc_Elegido + 2
    endif
    if m <= 1 then
        return 11 + b
    elseif m <= 6 then
        return 2 * (m - 1) - 1 + b
    elseif m == 7 then
        return 13 + b
    elseif m == 8 then
        return 15 + b
    endif
    return 17
endfunction
''')
cambia('''    if Rush_Modo then
        set Ronda_TemaActual = Ronda_Tema[IMaxBJ(1, IMinBJ(10, 2 * Ola_N - 1 + IntegerTertiaryOp(Rush_TemaB, 1, 0)))]
    endif
''', '''    // v26p: por la posición del mapa en el viaje (Ronda_TemaIndice), con los temas 11-17.
    if Rush_Modo then
        set Ronda_TemaActual = Ronda_Tema[Ronda_TemaIndice()]
    endif
''')
cambia('''        set Rush_TemaB = true
        call Ronda_TemaParar()
        call Ronda_TemaEmpezar()
''', '''        set Rush_TemaB = true
        // v26p: el mapa 9 sigue con el mismo tema (Challengers) las 10 tandas, sin volver a empezarlo.
        if Ronda_TemaActual == null or Ronda_TemaActual != Ronda_Tema[Ronda_TemaIndice()] then
            call Ronda_TemaParar()
            call Ronda_TemaEmpezar()
        endif
''')
cambia('sound Ronda_TemaActual = null\n', 'sound Ronda_TemaActual = null\n// v26p: Heat Capacity en el diálogo de llegada.\nsound Dlg_Tema = null\n')
cambia('    call Preload("war3mapImported\\\\OleadaTema9.mp3")\n',
       '    call Preload("war3mapImported\\\\OleadaTema9.mp3")\n' + ''.join(
           f'    call Preload("war3mapImported\\\\OleadaTema{i}.mp3")\n' for i in range(11, 18))
       + '    call Preload("war3mapImported\\\\DialogoTema.mp3")\n')

# ---------- 4. Heat Capacity durante el diálogo de llegada ----------
cambia('''function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
''', '''function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    // v26p: Heat Capacity mientras hablan (no en el epílogo); Dlg_Fin lo para y READY pone el tema de la oleada.
    if not Dlg_Epi and Dlg_Tema != null then
        call Ronda_TemaParar()
        call StartSound(Dlg_Tema)
    endif
''')
cambia('''function Dlg_Fin takes nothing returns nothing
    local integer i= 0
    if not Dlg_Espera then
''', '''function Dlg_Fin takes nothing returns nothing
    local integer i= 0
    // v26p: fin de Heat Capacity (también si el diálogo no llegó a abrirse).
    if Dlg_Tema != null then
        call StopSound(Dlg_Tema, false, false)
    endif
    if not Dlg_Espera then
''')

# ---------- 5. "Tus mejoras" sin las que están al máximo ----------
cambia('''        set q = Rush_HerQ[p * 8 + i]
        if q > 0 then
''', '''        set q = Rush_HerQ[p * 8 + i]
        // v26p: sin las que ya están en el nivel 7 (Leon).
        if q > 0 and q < 7 then
''')
cambia('''        set t = Arm_Tier[p * 7 + i]
        if t > 0 then
            set s = Arm_TierTexto(t) + " " + Arm_Nombre[i * 7 + t - 1]
''', '''        set t = Arm_Tier[p * 7 + i]
        // v26p: sin las armas en T7.
        if t > 0 and t < 7 then
            set s = Arm_TierTexto(t) + " " + Arm_Nombre[i * 7 + t - 1]
''')
cambia('''            set n = Tec_Niv[p * 200 + x]
            if n > 0 and x != 58 then
                if Tec_T6[x] > 0. and Tec_Max[x] >= 6 then
''', '''            set n = Tec_Niv[p * 200 + x]
            // v26p: sin las técnicas en su nivel o tier 7.
            if Tec_T6[x] > 0. and Tec_Max[x] >= 6 then
                set q = n
            else
                set q = IMaxBJ(n, Rush_TNiv[p * 200 + x])
            endif
            if n > 0 and x != 58 and q < 7 then
                if Tec_T6[x] > 0. and Tec_Max[x] >= 6 then
''')
cambia('''                call Info_Add2(Pan_Tex(x), "|cffb4dcff" + s + "|r")
            endif
            set x = x + 1
        endloop
    endif
endfunction
''', '''                call Info_Add2(Pan_Tex(x), "|cffb4dcff" + s + "|r")
            endif
            set x = x + 1
        endloop
    endif
    // v26p: con todo al máximo la pantalla no queda vacía.
    if Info_N == 0 then
        call Info_Add2(0, "Todas tus mejoras están al máximo.")
    endif
endfunction
''')

# ---------- 6. Variantes ----------
if opcion == '--jugadores':
    cambia('constant integer Vidas_INICIO = 5\n', 'constant integer Vidas_INICIO = 35\n')
if prueba:
    fin = 'call PreloadGenEnd("lat\\\\v26p-1.txt")'
    if opcion == '--lan':
        fin = 'call PreloadGenEnd("lat\\\\v26p-lan-j" + I2S(GetPlayerId(GetLocalPlayer())) + ".txt")'
    cambia('call PreloadGenEnd("lat\\\\v26o-1.txt")', fin)
    cambia('call Reg("inicio v26o-prueba")', 'call Reg("inicio v26p-' + ('lan' if opcion else 'prueba') + '")')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26p: modo en la selección, cuadros fuera, músicas de 9 mapas, Heat Capacity, Tus mejoras sin máximos', opcion,
      '(prueba)' if prueba else '')
