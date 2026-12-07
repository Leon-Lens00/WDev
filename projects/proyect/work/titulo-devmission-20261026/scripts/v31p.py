#!/usr/bin/env python3
"""v31p (05/12/2026): habilidad 'AUIt' (U) en el controlador para apagar o encender la interfaz de ese jugador.
Leon: "esa desactivacion agregala a una habilidad al personaje del jugador para desactivar o no, asi como el mapa
original" (InventorySys abre su panel con una habilidad del héroe).
Apagada (UI_Off[p+1]):
- no corre su interfaz por jugador (HB_Jugador); la cámara del sistema sigue igual (misma altura y ángulo);
- sus piezas (HealthBars__Dummy, grupo UI_G[p]) suben a 5000 al apagar, fuera de la vista;
- toda pieza colocada con su cámara (HealthBars__Place) sube a 5000 en vez de colocarse;
- sus textos (UIText con su cámara) se ocultan en cada pasada y vuelven al encender;
- las barras sobre las unidades no se dibujan para él (alfa 0 sólo en su cliente; el resto igual).
Todo lo que cambia el estado es común (UI_Off se cambia en el evento de la habilidad); sólo el alfa de barras es local.
Uso: v31p.py ENTRADA.j SALIDA.j
"""
import sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n):
    global src
    assert src.count(v) == 1, (src.count(v), v[:120])
    src = src.replace(v, n)
src = src.replace('globals\n', 'globals\n    // v31p: interfaz apagada por jugador (índice p + 1; 0 = cámara sin dueño).\n'
                  '    boolean array UI_Off\n    integer array UI_CamP\n    group array UI_G\n    integer UI_Pj = 0\n'
                  '    boolean UI_OffLocal = false\n', 1)
cambia('    set Game_Cam[p]=s__Camera_create()\n',
       '    set Game_Cam[p]=s__Camera_create()\n    set UI_CamP[Game_Cam[p]] = p + 1\n')
cambia("    call UnitAddAbility(Game_Ctrl[p], 'Ard1')\n",
       "    call UnitAddAbility(Game_Ctrl[p], 'Ard1')\n    call UnitAddAbility(Game_Ctrl[p], 'AUIt')\n")
cambia("    call RegisterSpellEffectEvent('ATb4', function Cop_Bombardeo)\n",
       "    call RegisterSpellEffectEvent('ATb4', function Cop_Bombardeo)\n    call RegisterSpellEffectEvent('AUIt', function UI_Alternar)\n")
cambia('''        if HealthBars__Bound[p] then
            set HB_P = p
            call TriggerEvaluate(HB_TrgJ)''', '''        if HealthBars__Bound[p] and not UI_Off[p + 1] then
            set HB_P = p
            call TriggerEvaluate(HB_TrgJ)''')
# Piezas de cada jugador al grupo UI_G[p].
cambia('''    call SetUnitVertexColor(u, 255, 255, 255, alpha)
    return u
endfunction
''', '''    call SetUnitVertexColor(u, 255, 255, 255, alpha)
    if p >= 0 and p < 12 then
        if UI_G[p] == null then
            set UI_G[p] = CreateGroup()
        endif
        call GroupAddUnit(UI_G[p], u)
    endif
    return u
endfunction

function UI_Subir takes nothing returns nothing
    call SetUnitFlyHeight(GetEnumUnit(), 5000., 0.)
endfunction

function UI_Alternar takes nothing returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(GetTriggerUnit()))
    local integer i = 0
    local integer t
    if p < 0 or p > 11 then
        return
    endif
    set UI_Off[p + 1] = not UI_Off[p + 1]
    if UI_Off[p + 1] then
        if UI_G[p] != null then
            call ForGroup(UI_G[p], function UI_Subir)
        endif
    else
        loop
            exitwhen i >= s__UIText_CountShow
            set t = s__UIText_AllShow[i]
            if UI_CamP[s__UIText_camera[t]] == p + 1 then
                call SetTextTagVisibility(s__UIText_text[t], true)
            endif
            set i = i + 1
        endloop
    endif
    if GetLocalPlayer() == Player(p) then
        set UI_OffLocal = UI_Off[p + 1]
    endif
endfunction
''')
def funcion(cab):
    i = src.index(cab)
    j = src.index('endfunction\n', i) + len('endfunction\n')
    return i, j
# Colocación: si el dueño de la cámara tiene la interfaz apagada, la pieza sube fuera de la vista.
i, j = funcion('function HealthBars__Place takes unit u,integer cam,real px,real py,real range returns nothing\n')
f = src[i:j]
assert f.count('    local real ') == 5 and f.count('    call MoveLocation(') == 1, f
k = f.index('    call MoveLocation(')
f = f[:k] + '    if UI_Off[UI_CamP[cam]] then\n        call SetUnitFlyHeight(u, 5000., 0)\n        return\n    endif\n' + f[k:]
src = src[:i] + f + src[j:]
# Textos: ocultos mientras su dueño tenga la interfaz apagada (vuelven a verse en UI_Alternar).
i, j = funcion('        function s__UIText_update takes integer this returns nothing\n')
f = src[i:j]
assert f.count('    call MoveLocation(') == 1, f
k = f.index('    call MoveLocation(')
f = f[:k] + '    if UI_Off[UI_CamP[cam]] then\n        call SetTextTagVisibility(s__UIText_text[this], false)\n        return\n    endif\n' + f[k:]
src = src[:i] + f + src[j:]
# Barras sobre las unidades: alfa 0 sólo en el cliente que apagó su interfaz.
cambia('    if ver then\n        call SetUnitVertexColor(b, 255, 255, 255, 255)',
       '    if ver and not UI_OffLocal then\n        call SetUnitVertexColor(b, 255, 255, 255, 255)')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v31p ok')
