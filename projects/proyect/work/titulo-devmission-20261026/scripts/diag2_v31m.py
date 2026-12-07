#!/usr/bin/env python3
"""diag2-v31m (05/12/2026), sobre v31m-diag: ciclo automático que apaga por turnos un sistema y mide con perf.
"-ciclo" arranca: 5 grupos, dos vueltas; cada uno 10 s apagado y 5 s encendido (2,5 min). Al empezar y al terminar escribe
lat\\v31m-ciclo.txt (la hora del archivo sincroniza con perf). El aviso amarillo dice qué módulo está apagado.
Uso: diag2_v31m.py ENTRADA.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
MODS = ['Ronda_Hud','Racha_Hud','Chat_Hud','Arm_Hud','Sup_Hud','Punt_Hud','Mut_Hud','Premio_Hud','Mis_Hud','Evo_Hud',
        'Chr_Hud','Aviso_Hud','Ref_Hud','DevJefe_Poner','DevJefeB_Poner','JefePres_Poner','JefeBarra_Poner','DevTienda_Hud',
        'Evo_Tic','Mis_Tic','Chr_Tic','Ref_Tick','Racha_Paso','Cur_Tick','Cop_Tick','Tx_Tick','Por_Tic','Rev_Tic',
        'Boss_Tick','DevJefe_Mirar','Cadaver_Latido','SyncT_Tic','Tec_Vigila','Tramo_Tic','Reg_Tick','Bot_Tick',
        'Barras_Enemigos','Barras_Heroes','Ola_Tic']
GRUPO = {'Evo_Hud':1,'Evo_Tic':1,'Mis_Hud':2,'Mis_Tic':2,'Mut_Hud':3,'Premio_Hud':3,'Sup_Hud':3,'Punt_Hud':3,
         'Barras_Enemigos':5,'Barras_Heroes':5,'Ola_Tic':5,'Cur_Tick':5,'Cop_Tick':5,'Tx_Tick':5,'Por_Tic':5,'Rev_Tic':5,
         'Boss_Tick':5,'DevJefe_Mirar':5,'Cadaver_Latido':5,'SyncT_Tic':5,'Tec_Vigila':5,'Tramo_Tic':5,'Reg_Tick':5,
         'Bot_Tick':5,'Chr_Tic':5,'Ref_Tick':5,'Racha_Paso':5}
NOMG = ['', 'Evo (HUD y reloj)', 'Misiones (HUD y reloj)', 'Mutaciones, premios y puntos (HUD)', 'Resto del HUD', 'Relojes y barras']
n_ok = 0
for k0, f in enumerate(MODS, 1):
    k = GRUPO.get(f, 4)
    m = re.search(r'^function %s takes [^\n]* returns nothing\r?\n((?:\s*local [^\n]*\n)*)' % re.escape(f), src, re.M)
    if not m:
        print('falta', f); continue
    src = src[:m.end()] + '    if Diag_Off == %d then\n        return\n    endif\n' % k + src[m.end():]
    n_ok += 1
names = ''.join('    set Diag_Nom[%d] = "%s"\n' % (k, NOMG[(k - 1) % 5 + 1]) for k in range(1, 11))
src = src.replace('globals\n', 'globals\n    integer Diag_Off = 0\n    integer Diag_K = 0\n    integer Diag_S = 0\n    string array Diag_Nom\n    timer Diag_Ci = CreateTimer()\n', 1)
fun = '''function Diag_Marca takes string s returns nothing
    call PreloadGenClear()
    call PreloadGenStart()
    call Preload(s + " t " + R2S(TimerGetElapsed(Diag_T)))
    call PreloadGenEnd("lat\\\\v31m-ciclo-" + s + ".txt")
endfunction
function Diag_Paso takes nothing returns nothing
    set Diag_S = Diag_S + 1
    if Diag_S == 1 then
        set Diag_K = Diag_K + 1
        if Diag_K > %d then
            set Diag_Off = 0
            call PauseTimer(Diag_Ci)
            call Diag_Marca("fin")
            set Diag_Txt = "|cffffcc00diag: ciclo TERMINADO|r"
            call Diag_Mostrar()
            return
        endif
        set Diag_Off = ModuloInteger(Diag_K - 1, 5) + 1
        set Diag_Txt = "|cffffcc00diag " + I2S(Diag_K) + "/%d: " + Diag_Nom[Diag_K] + " apagado|r"
        call Diag_Mostrar()
    elseif Diag_S == 11 then
        set Diag_Off = 0
    elseif Diag_S >= 15 then
        set Diag_S = 0
    endif
endfunction
function Diag_Chat2 takes string s returns nothing
''' % (10, 10)
fun += names + '''    if s == "-ciclo" and Diag_K == 0 then
        set Diag_S = 0
        call Diag_Marca("inicio")
        call TimerStart(Diag_Ci, 1., true, function Diag_Paso)
    endif
endfunction
'''
i = src.index('function Diag_Chat takes')
src = src[:i] + fun + src[i:]
src = src.replace('function Diag_Chat takes string s returns nothing\n', 'function Diag_Chat takes string s returns nothing\n    call Diag_Chat2(s)\n', 1)
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('modulos', n_ok, 'de', len(MODS))
