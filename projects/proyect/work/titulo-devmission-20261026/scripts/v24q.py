#!/usr/bin/env python3
"""v24q (26/11/2026), sobre v24p: flujo de 2 oleadas por mapa (Leon, plan docs/planes/devmission-v24q.md).

- 2 oleadas por mapa (Ronda_Numero 5 y 10, 5 jefes por oleada); música y rótulos por oleada total (Ola_N 1..6).
- Al pasar de mapa: armas que se tienen suben solas al tier del mapa; mutaciones de nivel 1 pasan a nivel 2.
  El arma nueva entra al tier del mapa. Sin "Subir tier" en la mano de Armas.
- Mutación Evo sin votación: tras cada oleada, 5 al azar por grupo (jefe, élites, comunes) suben un nivel;
  la sección de mutación de la tienda queda bloqueada. Cuadro del resultado: 5 iconos por grupo, 20 s.
- Descanso 45 s. Sin textos de chat de "Mejoras del héroe" ni "Mutación Evo/sorpresa".
- Misiles con la mitad de intervalo. Voz de READY 0,75 s antes (1,15 s).
- Cajas de élite: +1 cargador al cartucho (hasta 10 cargadores); el tope normal del cargador no cambia.
  Zona verde: recarga un cargador (no baja lo que sobra). Vida máxima del controlador igual a la del héroe.
- Jefes: el siguiente sale donde estaba la bolsa del anterior, al cogerla o a los 60 s (sin parpadeo; si se
  acaba el tiempo cuenta como perdida).
- Vida por mapa pasado: comunes +100 %, élites +50 %, jefes +35 %.
- Intro: selección de héroe directa, sin la esfera de transición ni la presentación de Nereus; tras elegir,
  fundido y entrada al mapa.
Uso: v24q.py ENTRADA.j SALIDA.j (también sobre el j de v24p-prueba)
"""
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
    i = src.index(U('function %s takes' % nombre))
    return i, src.index('\nendfunction\n', i) + len('\nendfunction\n')


def antes_de(nombre, texto):
    global src
    i = src.index(U('function %s takes' % nombre))
    src = src[:i] + U(texto) + src[i:]


# ---------------------------------------------------------------- globales
cambia('''integer Ronda_Numero = 4
integer Ronda_Paso = 4
''', '''// v24q: 2 oleadas por mapa: Ronda_Numero 5 y 10, Ronda_Paso 5 (5 jefes por oleada).
integer Ronda_Numero = 5
integer Ronda_Paso = 5
''')
cambia('''integer Etapa_Hechas = 0
''', '''integer Etapa_Hechas = 0
// v24q: oleada total (1..6: música y rótulos), espera del jefe siguiente a la bolsa del anterior y Mutación Evo
// automática (5 por grupo: Mut_G5[k * 5 + i], Mut_GN[k]; iconos Mut_I5[p * 15 + k * 5 + i]).
integer Ola_N = 1
boolean Jefe_Espera = false
boolean Jefe_Mover = false
unit Jefe_Bolsa = null
real Jefe_X = 0.
real Jefe_Y = 0.
integer array Mut_G5
integer array Mut_GN
unit array Mut_I5
''')
cambia('constant integer Ronda_DESCANSO = 75', 'constant integer Ronda_DESCANSO = 45')

# ---------------------------------------------------------------- oleadas, música y rótulos
cambia('''    set Ronda_Paso = 4
    set Ronda_Numero = 4
    call DevWave_Marcadores()
''', '''    // v24q: 2 oleadas por mapa.
    set Ronda_Paso = 5
    set Ronda_Numero = 5
    set Ola_N = Ola_N + 1
    call DevWave_Marcadores()
''')
cambia('''    set Ronda_Paso = 3
    set Ronda_Numero = Ronda_Numero + 3
    call Ronda_Lanzar()''', '''    // v24q: segunda oleada del mapa.
    set Ronda_Paso = 5
    set Ronda_Numero = Ronda_Numero + 5
    set Ola_N = Ola_N + 1
    call Ronda_Lanzar()''')
cambia('    set Ronda_TemaActual = Ronda_Tema[Ronda_Numero]\n',
       '    // v24q: tema por oleada total (1..6).\n    set Ronda_TemaActual = Ronda_Tema[Ola_N]\n')
cambia('I2S((Ronda_Numero - 1) / 3)', 'I2S(Ola_N)', 2)
cambia('I2S(ModuloInteger((Ronda_Numero - 1) / 3, 3) + 1)', 'I2S(ModuloInteger(Ola_N - 1, 2) + 1)')

# ---------------------------------------------------------------- subida automática al pasar de mapa
cambia('''            set Etapa_Hechas = Etapa_Hechas + 1
''', '''            set Etapa_Hechas = Etapa_Hechas + 1
            // v24q: armas al tier del mapa y mutaciones de nivel 1 a nivel 2.
            call ExecuteFunc("Etapa_Subir")
''')
a, b = funcion('ArmC_Subir')
src = src[:b] + U('''
// v24q: arma e de p al tier del mapa (sin sonido); sólo si ya la tiene.
function Arm_AlDia takes integer p, integer e returns nothing
    local integer i = p * 7 + e
    local integer t = Arm_Tier[i]
    if t <= 0 then
        return
    endif
    loop
        exitwhen t >= 6 or Ronda_Pasadas() < Arm_Req(t + 1)
        set t = t + 1
    endloop
    if t != Arm_Tier[i] then
        set Arm_Tier[i] = t
        call Arm_Libro(p)
        set Arm_Clip[i] = Arm_MagJ(p, e * 6 + t - 1)
        set Arm_Rva[i] = Arm_ResJ(p, e * 6 + t - 1)
    endif
endfunction

// v24q: al cerrar un mapa (Ronda_AlTerminar): tiers de todas las armas y mutaciones de nivel 1.
function Etapa_Subir takes nothing returns nothing
    local integer p = 0
    local integer c
    local integer x = 0
    loop
        exitwhen p > 11
        if Game_On[p] then
            set c = 0
            loop
                exitwhen c > 6
                call Arm_AlDia(p, c)
                set c = c + 1
            endloop
        endif
        set p = p + 1
    endloop
    loop
        exitwhen x > 150
        if Mut_Es(x) and Mut_Nivel[x] == 1 then
            call Mut_Subir(x)
        endif
        set x = x + 1
    endloop
endfunction
''') + src[b:]
cambia('''    if x == 86 or x == 87 then
        call ArmC_Subir(p, e)
    elseif x == 88 then''', '''    if x == 86 or x == 87 then
        call ArmC_Subir(p, e)
        // v24q: el arma nueva entra al tier del mapa.
        if x == 87 then
            call Arm_AlDia(p, e)
        endif
    elseif x == 88 then''')
# Mano de Armas: sin Subir tier (los tiers suben solos); arma nueva sólo al cerrar un mapa.
cambia('''    set ArmC_Esp[p] = false
    set nw = 0
''', '''    set ArmC_Esp[p] = false
    set nw = 0
    // v24q: los tiers suben solos al pasar de mapa.
    set nu = 0
''')
cambia('((Etapa_Hechas == 0 and Ronda_Numero == 4) or Ronda_Numero >= Ronda_TOTAL)',
       'Ronda_Numero >= Ronda_TOTAL and not Esc_Final')

# ---------------------------------------------------------------- Mutación Evo automática
cambia('''    if n < Cua_NE and Mut_Tope < 6 then
        set Mut_Tope = Mut_Tope + 1
        set n = Mut_Bajo(ini, tam, Mut_Tope)
    endif''', '''    // v24q: hasta tener 5 (Cua_NE) por grupo.
    loop
        exitwhen n >= Cua_NE or Mut_Tope >= 6
        set Mut_Tope = Mut_Tope + 1
        set n = Mut_Bajo(ini, tam, Mut_Tope)
    endloop''')
cambia('''            set HerS_Desde[p] = IMaxBJ(0, Cua_Paso[p] - 3)
            set Cua_Paso[p] = 0
''', '''            set HerS_Desde[p] = IMaxBJ(0, Cua_Paso[p] - 3)
            // v24q: sin votación: la tienda empieza en las mejoras del héroe.
            set Cua_Paso[p] = 3
''')
a, b = funcion('Cua_Recuento')
src = src[:a] + U('''function Cua_Recuento takes nothing returns nothing
    local integer k = 0
    local integer c
    local integer x
    // v24q: sin votación: todas las candidatas del grupo (hasta 5) suben un nivel.
    loop
        exitwhen k > 2
        set Mut_GN[k] = Cua_Cnt[k]
        set Cua_Gana[k] = - 1
        set Cua_Gana[3 + k] = - 1
        set c = 0
        loop
            exitwhen c >= Cua_Cnt[k]
            set x = Cua_Cand[k * 5 + c]
            set Mut_G5[k * 5 + c] = x
            if c == 0 then
                set Cua_Gana[k] = x
                set Cua_GanaV[k] = 0
                set Cua_GanaE[k] = 2
            endif
            call Mut_Activar(x)
            set c = c + 1
        endloop
        set k = k + 1
    endloop
endfunction
''') + src[b:]
cambia('''    if k == 1 then
        return Cua_Paso[p] >= 3
    elseif k == 2 then''', '''    if k == 1 then
        // v24q: bloqueada (los enemigos mutan solos).
        return true
    elseif k == 2 then''')
cambia('''    if k == 1 then
        if Cua_Paso[p] < 3 then
            return "Elige 3 mejoras para|nlos enemigos (" + I2S(Cua_Paso[p]) + "/3)."
        endif
        return "|cff909090Hecho: entran en|nla próxima oleada.|r"
    endif''', '''    if k == 1 then
        // v24q: sin votación.
        return "|cff909090Bloqueada: los enemigos|nmutan solos.|r"
    endif''')
# Resultado: sin textos de chat; 20 s.
cambia('''        if Game_On[p] then
            call DisplayTimedTextToPlayer(Player(p), 0, 0, 8, "Mutación Evo: " + s)
            if z != "" then
                call DisplayTimedTextToPlayer(Player(p), 0, 0, 10, "Mutación sorpresa: " + z)
            endif
        endif
''', '''        // v24q: sin el resumen en el chat (lo enseña el cuadro).
''')
cambia('''    set Ronda_Fase = 3
    set Ronda_Resta = 8
''', '''    set Ronda_Fase = 3
    // v24q: 20 s (antes 8).
    set Ronda_Resta = 20
''')
cambia('''                call RemoveUnit(Mut_Ico[p * 3 + k])
                call RemoveUnit(Mut_Ico2[p * 3 + k])
                set Mut_Ico[p * 3 + k] = Punt_Pieza(p, 108. * 398. / 400., 108. * 398. / 400., Pan_Tex(IMaxBJ(0, Cua_Gana[k])))
                set Mut_Ico2[p * 3 + k] = Punt_Pieza(p, 108. * 398. / 400., 108. * 398. / 400., Pan_Tex(IMaxBJ(0, Cua_Gana[3 + k])))
''', '''                // v24q: hasta 5 iconos por grupo (Mut_I5); Mut_Ico y Mut_Ico2 quedan ocultos.
                set i = 0
                loop
                    exitwhen i > 4
                    if Mut_I5[p * 15 + k * 5 + i] != null then
                        call RemoveUnit(Mut_I5[p * 15 + k * 5 + i])
                        set Mut_I5[p * 15 + k * 5 + i] = null
                    endif
                    if i < Mut_GN[k] then
                        set Mut_I5[p * 15 + k * 5 + i] = Punt_Pieza(p, 44. * 398. / 400., 44. * 398. / 400., Pan_Tex(Mut_G5[k * 5 + i]))
                    endif
                    set i = i + 1
                endloop
''')
cambia('''function Cua_MuestraEmpezar takes nothing returns nothing
    local integer p = 0
    local integer k
''', '''function Cua_MuestraEmpezar takes nothing returns nothing
    local integer p = 0
    local integer k
    local integer i
''')
# Textos del cuadro: título del grupo y las 5 con su nivel.
a, b = funcion('Mut_GanaNom')
src = src[:a] + U('''function Mut_GanaNom takes integer k, string a, string sep returns string
    // v24q: título del grupo (5 mutaciones automáticas por grupo).
    if k == 0 then
        return a + "Jefe"
    elseif k == 1 then
        return a + "Élites"
    endif
    return a + "Comunes"
endfunction
''') + src[b:]
a, b = funcion('Mut_GanaDes')
src = src[:a] + U('''function Mut_GanaDes takes integer k returns string
    local string s = ""
    local integer i = 0
    local integer x
    // v24q: una línea por mutación, con el color y el número de su nivel.
    loop
        exitwhen i >= Mut_GN[k]
        set x = Mut_G5[k * 5 + i]
        if i > 0 then
            set s = s + "|n"
        endif
        set s = s + Mut_TierCol(Mut_Nivel[x]) + Cua_Nom[x] + " · Nivel " + I2S(Mut_Nivel[x]) + "|r"
        set i = i + 1
    endloop
    return s
endfunction
''') + src[b:]
cambia('''function Mut_Hud takes integer p, integer cam returns nothing
    local boolean shown
    local boolean txt
    local integer k = 0
''', '''function Mut_Hud takes integer p, integer cam returns nothing
    local boolean shown
    local boolean txt
    local integer k = 0
    local integer i
''')
cambia('''    elseif Mut_T > 7.5 then
        set a = RMinBJ(1., (Mut_T - 7.5) / 0.5)''', '''    elseif Mut_T > 19.5 then
        // v24q: 20 s.
        set a = RMinBJ(1., (Mut_T - 19.5) / 0.5)''')
cambia('''        call Hud_Ver(Mut_Ico[p * 3 + k], shown and Cua_Gana[k] >= 0)
        call Hud_Ver(Mut_Ico2[p * 3 + k], shown and Cua_Gana[3 + k] >= 0)
''', '''        call Hud_Ver(Mut_Ico[p * 3 + k], false)
        call Hud_Ver(Mut_Ico2[p * 3 + k], false)
        set i = 0
        loop
            exitwhen i > 4
            call Hud_Ver(Mut_I5[p * 15 + k * 5 + i], shown and i < Mut_GN[k])
            set i = i + 1
        endloop
''')
cambia('''        call HealthBars__Place(Mut_Ico[p * 3 + k], cam, cx - 62., 360. + dy, 398.)
        call HealthBars__Place(Mut_Ico2[p * 3 + k], cam, cx + 62., 360. + dy, 398.)
''', '''        // v24q: 5 iconos de 44 px cada 48 px.
        set i = 0
        loop
            exitwhen i >= Mut_GN[k] or i > 4
            call HealthBars__Place(Mut_I5[p * 15 + k * 5 + i], cam, cx - 96. + 48. * i, 360. + dy, 398.)
            set i = i + 1
        endloop
''')

# ---------------------------------------------------------------- textos de depuración del héroe
cambia('''            call DisplayTimedTextToPlayer(Player(p), 0, 0, 8, "Mejoras del héroe: " + Cua_Resumen[p])
''', '''            // v24q: sin el resumen de mejoras del héroe en el chat.
''')

# ---------------------------------------------------------------- misiles y READY
a, b = funcion('Arm_Datos')
fin = src.rindex('endfunction\n', a, b)
src = src[:fin] + U('''    // v24q: misiles (armas 0-5) con la mitad de intervalo.
    set Arm_Int[0] = Arm_Int[0] * 0.5
    set Arm_Int[1] = Arm_Int[1] * 0.5
    set Arm_Int[2] = Arm_Int[2] * 0.5
    set Arm_Int[3] = Arm_Int[3] * 0.5
    set Arm_Int[4] = Arm_Int[4] * 0.5
    set Arm_Int[5] = Arm_Int[5] * 0.5
''') + src[fin:]
cambia('    if Ready_T >= 1.9 and not Ready_Sono then', '    // v24q: voz 0,75 s antes.\n    if Ready_T >= 1.15 and not Ready_Sono then')

# ---------------------------------------------------------------- munición
cambia('''        // v24n: × (1 + cargadores de élite).
        return ( Arm_Mag[w] + IMaxBJ(Arm_NMag[i], R2I(I2R(Arm_Mag[w]) * Arm_BMag[i] + 0.5)) ) * ( 1 + Mag_Extra[p] )''',
       '''        // v24q: el tope del cargador ya no crece con las cajas de élite (suman al cartucho).
        return Arm_Mag[w] + IMaxBJ(Arm_NMag[i], R2I(I2R(Arm_Mag[w]) * Arm_BMag[i] + 0.5))''')
cambia('''                if Arm_Clip[a] < Arm_MagJ(p, w) or Arm_Rva[a] < Arm_ResJ(p, w) then''',
       '''                if Arm_Clip[a] < 10 * Arm_MagJ(p, w) or Arm_Rva[a] < Arm_ResJ(p, w) then''')
viejo = U('''        if Mag_Extra[p] < 9 then
            set Mag_Extra[p] = Mag_Extra[p] + 1
''')
i = src.index(viejo)
j = src.index('        endif\n', i) + len('        endif\n')
assert src.count(viejo) == 1 and 'set falta = true' in src[i:j] and src[i:j].count('endif') == 1, src[i:j]
src = src[:i] + U('''        // v24q: la caja suma un cargador al cartucho, hasta 10 cargadores.
''') + src[j:]
cambia('''                set Arm_Clip[a] = Arm_MagJ(p, w)
                set Arm_Rva[a] = IMinBJ(Arm_ResJ(p, w), Arm_Rva[a] + Arm_MagJ(p, w))''',
       '''                set Arm_Clip[a] = IMinBJ(Arm_Clip[a] + Arm_MagJ(p, w), 10 * Arm_MagJ(p, w))
                set Arm_Rva[a] = IMinBJ(Arm_ResJ(p, w), Arm_Rva[a] + Arm_MagJ(p, w))''')
cambia('''            set Arm_Clip[i]=Arm_MagJ(p, w)
            set Arm_Rva[i]=IMinBJ(Arm_ResJ(p, w), Arm_Rva[i] + Arm_MagJ(p, w))''',
       '''            // v24q: un cargador; lo que sobre de una caja de élite se queda.
            set Arm_Clip[i]=IMaxBJ(Arm_Clip[i], Arm_MagJ(p, w))
            set Arm_Rva[i]=IMinBJ(Arm_ResJ(p, w), Arm_Rva[i] + Arm_MagJ(p, w))''')
cambia('''                set n=IMinBJ(Arm_MagJ(p, Arm_W(p)) - Arm_Clip[i], Arm_Rva[i])''',
       '''                set n=IMaxBJ(0, IMinBJ(Arm_MagJ(p, Arm_W(p)) - Arm_Clip[i], Arm_Rva[i]))''')

# ---------------------------------------------------------------- vida máxima del controlador
antes_de('Arm_MagJ', '''function Ctrl_Vida takes unit a, unit c returns nothing
        // v24q: el controlador con la misma vida máxima que el héroe (se quedaba en 90).
        local real d = GetUnitState(a, UNIT_STATE_MAX_LIFE) - GetUnitState(c, UNIT_STATE_MAX_LIFE)
        if d >= 1. then
            call BM_VidaMax(c, R2I(d + 0.5))
        elseif d <= - 1. then
            call BM_VidaMax(c, - R2I(0.5 - d))
        endif
    endfunction

    ''')
cambia('''                call SetWidgetLife(s__RapidPair_controller[this], GetWidgetLife(s__RapidPair_actor[this]))''',
       '''                call Ctrl_Vida(s__RapidPair_actor[this], s__RapidPair_controller[this])
                call SetWidgetLife(s__RapidPair_controller[this], GetWidgetLife(s__RapidPair_actor[this]))''')

# ---------------------------------------------------------------- jefe siguiente en la bolsa del anterior
cambia('''        call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 2)
''', '''        set k = Bolsa_N
        call Bolsa_Soltar(GetUnitX(u), GetUnitY(u), 2)
        // v24q: el jefe siguiente espera a esta bolsa (Bolsa_Tick lo suelta en ella).
        if RazaJ_K(id) >= 0 and Bolsa_N > k then
            set Jefe_Bolsa = Bolsa_U[Bolsa_N - 1]
            set Jefe_Espera = true
        endif
''')
cambia('''        if cogida then
            call Bolsa_Quitar(i)
''', '''        // v24q: bolsa del jefe cogida o pasados sus 60 s: el siguiente sale ahí.
        if Jefe_Bolsa != null and Bolsa_U[i] == Jefe_Bolsa and (cogida or Bolsa_T[i] <= 0.) then
            set Jefe_X = GetUnitX(Jefe_Bolsa)
            set Jefe_Y = GetUnitY(Jefe_Bolsa)
            set Jefe_Mover = true
            set Jefe_Espera = false
            set Jefe_Bolsa = null
        endif
        if cogida then
            call Bolsa_Quitar(i)
''')
cambia('''            if Bolsa_T[i] < 5. then
                set a = 255''', '''            // v24q: la del jefe no parpadea.
            if Bolsa_T[i] < 5. and GetUnitTypeId(Bolsa_U[i]) != 'nbg2' then
                set a = 255''')
cambia('''            if s__WaveSlot_isBoss[s] and not JefePres_Lista then''',
       '''            // v24q: el jefe espera también a que se recoja la bolsa del anterior (o pasen sus 60 s).
            if s__WaveSlot_isBoss[s] and Jefe_Espera then
                return false
            endif
            if s__WaveSlot_isBoss[s] and not JefePres_Lista then''')
cambia('''    call DevJefe_Limpiar()
    set DevJefe=GetWaveEventUnit()
''', '''    call DevJefe_Limpiar()
    set DevJefe=GetWaveEventUnit()
    // v24q: donde estaba la bolsa del jefe anterior.
    if Jefe_Mover then
        set Jefe_Mover = false
        call SetUnitPosition(DevJefe, Jefe_X, Jefe_Y)
    endif
''')
cambia('''    set DevJefe_Llamadas=0
    call Bolsa_Ronda()
''', '''    set DevJefe_Llamadas=0
    set Jefe_Espera = false
    set Jefe_Mover = false
    set Jefe_Bolsa = null
    call Bolsa_Ronda()
''')

# ---------------------------------------------------------------- vida por mapa
cambia('''        set f = f + Etapa_Hechas
''', '''        // v24q: el aumento por mapa va aparte, después de Mut_Vida.
''')
cambia('''    call Mut_Vida(u, f)
''', '''    call Mut_Vida(u, f)
    // v24q: por mapa pasado, comunes +100 %, élites +50 % y jefes +35 % de su vida ya ajustada.
    if Etapa_Hechas > 0 then
        if g == 2 then
            set fac = 1.
        elseif g == 1 then
            set fac = 0.5
        else
            set fac = 0.35
        endif
        call BM_VidaMax(u, R2I(GetUnitState(u, UNIT_STATE_MAX_LIFE) * fac * Etapa_Hechas + 0.5))
        call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    endif
''')

# ---------------------------------------------------------------- intro: selección directa, sin Nereus
cambia('''    set Hero_Arm = CreateUnit(CAMERA_DUMMY_PLAYER, 'uida', Title_WX(419, d), Title_WY(960, d), 90)
    call UnitAddAbility(Hero_Arm, s__Interface_DESTROYER_FORM_ID)
    call UnitRemoveAbility(Hero_Arm, s__Interface_DESTROYER_FORM_ID)
    call UnitAddAbility(Hero_Arm, s__Interface_LOCUST_ID)
    call UnitRemoveAbility(Hero_Arm, s__Interface_LOCUST_ID)
    call SetUnitFlyHeight(Hero_Arm, Title_D() + Title_Eye - d + 620 * Panel_ArmScale, 0)
    call SetUnitScale(Hero_Arm, Panel_ArmScale, Panel_ArmScale, Panel_ArmScale)
    call SetUnitAnimationByIndex(Hero_Arm, 0)
    call TimerStart(CreateTimer(), 5.6, false, function Hero_Show)
    call TimerStart(CreateTimer(), 0.02, true, function Hero_ArmTick)
''', '''    // v24q: selección directa, sin la esfera de transición.
    call TimerStart(CreateTimer(), 0., false, function Hero_Show)
''')
cambia('''    call TimerStart(GetExpiredTimer(), 2.4, false, function Hero_Go)''',
       '''    // v24q: 0,5 s (antes 2,4, tras la transición).
    call TimerStart(GetExpiredTimer(), 0.5, false, function Hero_Go)''')
antes_de('Esc_Saltar', '''// v24q: tras el fundido a negro, fuera el tablero y entrada al mapa (sin la presentación de Nereus).
function Esc_Entrar takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call Pres_HideBoard()
    call ExecuteFunc("Pres_Finish")
endfunction

''')
cambia('''    call Esc_SinTablero()
    call Pres_Begin()
endfunction''', '''    call Esc_SinTablero()
    // v24q: fundido y al mapa, sin Pres_Begin.
    call StopMusic(true)
    call Pres_Black(0, 255, 1.0)
    call TimerStart(CreateTimer(), 1.2, false, function Esc_Entrar)
endfunction''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24q: 2 oleadas por mapa, Mutación Evo automática, subida por mapa, jefes en la bolsa, munición, intro directa')
