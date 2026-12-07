#!/usr/bin/env python3
"""v32b (05/12/2026): rework de interfaz, paso 2. Sobre v32a.
Leon (v32a): "mejoro mucho, menos bajones". Meta: optimizar lo más posible.
- HealthBars__Place y UIText_setPosition: si la pieza ya está en la lista con el mismo destino, sólo se marca viva
  (sin proyectar). Las piezas quietas en pantalla salen casi gratis.
- Paneles ocultos (Punt_Hud, Mut_Hud, MalC_Hud): una pasada para ocultar y luego salen al momento.
- Codex: Esc_HT se vacía al desaparecer la pieza (guardaba la unidad y no liberaba su handle); Bolsa_Soltar no pasa
  del tope 60 por la llamada interna; Ink_Tick no se pausa con rayos de Lob (Lgt_N) o maldiciones de Shinigami.
Uso: v32b.py ENTRADA.j SALIDA.j
"""
import sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n, veces=1):
    global src
    assert src.count(v) == veces, (src.count(v), v[:120])
    src = src.replace(v, n)
src = src.replace('globals\n', 'globals\n    // v32b\n    boolean array PuntH_Oc\n    boolean array MutH_Oc\n    boolean array MalH_Oc\n', 1)

# Place: mismo destino -> sólo viva.
cambia('''        call SaveInteger(UI_HT, 0, h, k)
        set UIP_U[k] = u
        set UIP_Pos[k] = 0
    endif
    call UI_Desfase(cam, px, py, range)''', '''        call SaveInteger(UI_HT, 0, h, k)
        set UIP_U[k] = u
        set UIP_Pos[k] = 0
    elseif UIP_Pos[k] != 0 and px == UIP_Px[k] and py == UIP_Py[k] and range == UIP_R[k] and cam == UIP_Cam[k] and UIP_Ver[k] == UIC_Ver[cam] and UI_T - UIP_St[k] <= 8 then
        set UIP_St[k] = UI_T
        return
    endif
    call UI_Desfase(cam, px, py, range)''')
# Ojo: al mantener T0 viejo, a ya vale 1 y la pieza queda en X1 (su destino). Si luego cambia, Per sale de UI_T - St.
# setPosition: mismo sitio -> sólo viva.
cambia('''            local boolean salto = RAbsBJ(minx - s__UIText_minx[this]) > 0.4 or RAbsBJ(maxy - s__UIText_maxy[this]) > 0.7
''', '''            local boolean salto
            if minx == s__UIText_minx[this] and maxy == s__UIText_maxy[this] and UTX_Ok[this] and s__UIText_displayed[this] and UTX_Cam[this] == cam and UTX_Ver[this] == UIC_Ver[cam] and UI_T - UTX_St[this] <= 8 then
                set UTX_St[this] = UI_T
                return
            endif
            set salto = RAbsBJ(minx - s__UIText_minx[this]) > 0.4 or RAbsBJ(maxy - s__UIText_maxy[this]) > 0.7
''')
# Esc_HT: liberar al desaparecer la unidad.
cambia('''            call RemoveSavedInteger(UI_HT, 0, GetHandleId(u))''', '''            if GetUnitTypeId(u) == 0 then
                call FlushChildHashtable(Esc_HT, GetHandleId(u))
            endif
            call RemoveSavedInteger(UI_HT, 0, GetHandleId(u))''')

# Paneles ocultos.
cambia('''    set shown = Punt_Visible(p) and Punt_T >= 0.25
''', '''    set shown = Punt_Visible(p) and Punt_T >= 0.25
    if not shown then
        if PuntH_Oc[p] then
            return
        endif
        set PuntH_Oc[p] = true
    else
        set PuntH_Oc[p] = false
    endif
''')
cambia('''    set shown = Mut_T >= 0. and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
''', '''    set shown = Mut_T >= 0. and HealthBars__Visible and Game_On[p] and not Shop_Open[p]
    if not shown then
        if MutH_Oc[p] then
            return
        endif
        set MutH_Oc[p] = true
    else
        set MutH_Oc[p] = false
    endif
''')
cambia('''    if MalC_Bg[p * 6] == null then
        if GetLocalPlayer() == Player(p) then''', '''    if not on and MalC_Bg[p * 6] != null then
        if MalH_Oc[p] then
            return
        endif
        set MalH_Oc[p] = true
    else
        set MalH_Oc[p] = false
    endif
    if MalC_Bg[p * 6] == null then
        if GetLocalPlayer() == Player(p) then''')

# Bolsa: tope tras la llamada interna.
cambia('''            if Mis_Tipo == 2 and Mis_Estado == 0 then
                call Bolsa_Soltar(x + 70., y, 10)
            endif''', '''            if Mis_Tipo == 2 and Mis_Estado == 0 then
                call Bolsa_Soltar(x + 70., y, 10)
                if Bolsa_N >= 60 then
                    return
                endif
            endif''')
# Ink_Tick: no pausar con rayos de Lob ni maldiciones de Shinigami.
cambia('''    if Ink_N == 0 and Lev_N == 0 and Kb_N == 0 and Dsa_N == 0 and Ilr_N == 0 and Frz_N == 0 and Shi_Orb == 0 and Lsg_N == 0 and Lob_Orb == 0 then''',
       '''    if Ink_N == 0 and Lev_N == 0 and Kb_N == 0 and Dsa_N == 0 and Ilr_N == 0 and Frz_N == 0 and Shi_Orb == 0 and Lsg_N == 0 and Lob_Orb == 0 and Lgt_N == 0 and Shi_MalN == 0 then''')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32b ok')
