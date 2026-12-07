#!/usr/bin/env python3
"""v32n (06/12/2026): fuera las piezas de interfaz que se crean y nunca se muestran (Leon: "hay que borrarla, esa ya no
la usamos hace mas de varios parche, verifica el resto de contenido ya que en mayoria hemos suprimido los cuadros").

Desde v32e (texto en lugar de cuadros) estas piezas se creaban por jugador y sólo se ocultaban:
- Ronda_Icono ('hbi2', RondaIcono): 1 por jugador; con Ronda_Color.
- Arma: Arm_Iconos (7), Arm_Blindaje, Bat_Barra, Sob_Marco, Sob_Barra, Dash_Ico: 12 por jugador.
- Rachas: Racha_Caja, Racha_Marco y Racha_Cara por tarjeta: 15 por jugador.
- Localizador del golem: DevTienda_Icono ('hbjt') y DevTienda_Esfera ('ubjt', TiendaEsfera): 2 por jugador; con
  DevTienda_Poner (sólo las ocultaba).
- Mutaciones: Mut_Ico y Mut_Ico2: 6 por jugador.
- Barra de jefe: JefeBarra_Pieza/PiezaB ('yk', modelos ya quitados en v32n), JefeBarra_Nombre/NombreB y el texttag
  JefeBarra_TxB: hasta 4 piezas y 1 texttag por jugador y jefe. Se queda su estado (JefeBarra_Estado, que suelta al
  jefe) y el porcentaje en texto; "hay barra" pasa a JefeBarra_Estado != 0 y "hay jefe B" a JefeBarra_HayB.
Uso: hud_muerto_v32n.py J_ENTRADA J_SALIDA
"""
import re
import sys

src = open(sys.argv[1], 'rb').read().decode('latin-1')


def r(a, b, n=1):
    global src
    c = src.count(a)
    assert c == n, (c, a[:80])
    src = src.replace(a, b)


def quita_lineas(patron, n):
    """Quita las líneas enteras que casan con el patrón (regex de línea)."""
    global src
    rx = re.compile(r'^[ \t]*' + patron + r'[^\n]*\n', re.M)
    c = len(rx.findall(src))
    assert c == n, (c, patron)
    src = rx.sub('', src)


def quita_funcion(nombre):
    global src
    m = re.search(r'^function ' + nombre + r' takes.*?^endfunction\n', src, re.M | re.S)
    assert m, nombre
    src = src[:m.start()] + src[m.end():]


# ---- icono de ronda
quita_lineas(r"set Ronda_Icono\[p\]=HealthBars__Dummy\('hbi2' , p\)", 1)
quita_lineas(r"call Hud_Ver\(Ronda_Icono\[p\], false\)", 1)
quita_lineas(r"call Ronda_Color\(p\)", 1)
quita_funcion('Ronda_Color')

# ---- arma, batería, sobrecarga y dash
r('''    loop
        exitwhen c > 6
        set Arm_Iconos[p * 7 + c] = HealthBars__Dummy('uidb', p)
        call SetUnitVertexColor(Arm_Iconos[p * 7 + c], 255, 255, 255, 0)
        call UnitAddAbility(Arm_Iconos[p * 7 + c], s__Interface_LOCUST_ID)
        call UnitRemoveAbility(Arm_Iconos[p * 7 + c], s__Interface_LOCUST_ID)
        call Arm_Foto(Arm_Iconos[p * 7 + c], 108., 54., Cat_Tex[c])
        set c = c + 1
    endloop
    set Arm_Icono[p] = Arm_Iconos[p * 7 + 6]
''', '')
for v in ('Arm_Blindaje', 'Bat_Barra', 'Sob_Marco', 'Sob_Barra', 'Dash_Ico'):
    quita_lineas(r'(set %s\[p\] = HealthBars__Dummy|call UnitAddAbility\(%s\[p\]|call UnitRemoveAbility\(%s\[p\]|'
                 r'call Arm_Foto\(%s\[p\]|call Hud_Ver\(%s\[p\], false\))' % ((v,) * 5), 5)
r('''    if Arm_Icono[p] == null then
        return
    endif
    // v32e: sin iconos ni barras;''', '''    if Arm_NombreUI[p] == 0 then
        return
    endif
    // v32e: sin iconos ni barras;''')
quita_lineas(r'call Hud_Ver\(Arm_Icono\[p\], false\)', 1)

# ---- rachas
for v in ('Racha_Caja', 'Racha_Marco'):
    quita_lineas(r'(set %s\[p \* 5 \+ i\] = HealthBars__Dummy|call UnitAddAbility\(%s\[p \* 5 \+ i\]|'
                 r'call UnitRemoveAbility\(%s\[p \* 5 \+ i\]|call Racha_Foto\(%s\[p \* 5 \+ i\]|'
                 r'call Hud_Ver\(%s\[v\], false\))' % ((v,) * 5), 5)
quita_lineas(r'(set Racha_Cara\[\( p \* 5 \+ i \) \* 2(?: \+ 1)?\] = |call UnitAddAbility\(Racha_Cara\[|'
             r'call UnitRemoveAbility\(Racha_Cara\[|call Racha_Foto\(Racha_Cara\[|// v20z: una pieza de interfaz con el '
             r'icono del personaje|call Hud_Ver\(Racha_Cara\[v \* 2\], false\))', 7)

# ---- localizador del golem
r('''    if DevTienda_Icono[p] == null then
        set DevTienda_Icono[p]=HealthBars__Dummy('hbjt' , p)
        call Hud_Ver(DevTienda_Icono[p], false)
        set DevTienda_Esfera[p]=HealthBars__Dummy('ubjt' , p)
        call UnitAddAbility(DevTienda_Esfera[p], s__Interface_LOCUST_ID)
        call UnitRemoveAbility(DevTienda_Esfera[p], s__Interface_LOCUST_ID)
        call Esc_Pon(DevTienda_Esfera[p], 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ), 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ), 60. * ( 0.544 / 718.18930543 ) * 397. / ( 2. * 78.54 ))
        call Hud_Ver(DevTienda_Esfera[p], false)
''', '''    if Bolsa_Icono[p * 6] == null then
''')
quita_lineas(r'call DevTienda_Poner\(p , cam\)', 1)
quita_funcion('DevTienda_Poner')

# ---- mutaciones
quita_lineas(r'(set Mut_Ico2?\[p \* 3 \+ k\] = Punt_Pieza|call Hud_Ver\(Mut_Ico2?\[p \* 3 \+ k\], false\))', 4)

# ---- barra de jefe
m = re.search(r'^function JefeBarra_Quitar takes nothing returns nothing\n.*?^endfunction\n', src, re.M | re.S)
src = src[:m.start()] + '''function JefeBarra_Quitar takes nothing returns nothing
    // v32n: sin piezas de barra ni nombre (ocultas desde v32e); sólo el estado.
    set JefeBarra_HayB = false
    set JefeBarra_Estado = 0
endfunction
''' + src[m.end():]
quita_lineas(r'(set JefeBarra_(Pieza|Nombre)B?\[p\] = |call Esc_Pon\(JefeBarra_PiezaB?\[p\]|'
             r'call Hud_Ver\(JefeBarra_(Pieza|Nombre)B?\[p\], false\)|call JefePres_AlfaC?\(p, JefeBarra_NombreB?\[p\]|'
             r'call SetUnitAnimationByIndex\(JefeBarra_PiezaB?\[p\], 0\)|// v23e: el nombre del jefe debajo de la barra|'
             r'set JefeBarra_TxB\[p\] = |call SetTextTagPermanent\(s__UIText_text\[JefeBarra_TxB|'
             r'call JefeTx_Color\(JefeBarra_TxB|call s__UIText_show\(JefeBarra_TxB)', 23)
r('''    local integer id = 'yk00' + JefePres_Raza * 256 + JefePres_N - 1
    local integer nombre = 'YN00' + JefePres_Raza * 256 + JefePres_N - 1
''', '')
r('''            if JefePres_HayB() then
                set JefeBarra_PctB[p] = - 1''', '''            if JefeBarra_HayB then
                set JefeBarra_PctB[p] = - 1''')
r('''    call JefeBarra_Quitar()
    if JefeBarra_Reloj == null then''', '''    call JefeBarra_Quitar()
    set JefeBarra_HayB = JefePres_HayB()
    if JefeBarra_Reloj == null then''')
r('''    if JefeBarra_Pieza[p] == null then
        return
    endif''', '''    if JefeBarra_Estado == 0 then
        return
    endif''')
r('''    if JefeBarra_PiezaB[p] != null then
    endif
''', '')
r('if JefeBarra_PiezaB[p] != null then', 'if JefeBarra_HayB then')
r('if JefeBarra_Pieza[p] == null then', 'if JefeBarra_Estado == 0 then')
r('''            // v17n: la barra del jefe tambi\xe9n.
            if JefeBarra_Pieza[i] != null then
                call SetUnitVertexColor(JefeBarra_Pieza[i], R2I(255. * (1. - JefeTx_F) + 11. * JefeTx_F), R2I(255. * (1. - JefeTx_F) + 16. * JefeTx_F), R2I(255. * (1. - JefeTx_F) + 34. * JefeTx_F), 255)
            endif
''', '')

# ---- tabla de resultados: sólo la de Rush ('DSP6', PuntTablaRush); la normal 'DSP4' (PuntTabla) ya no sale.
r("IntegerTertiaryOp(true, 'DSP6', 'DSP4')", "'DSP6'")
r("// v20a: tabla 'DSP4' y lado 'DSP5'", "// v20a: tabla (v32n: sólo la de Rush, 'DSP6') y lado 'DSP5'")
assert "'DSP4'" not in src

# ---- globales sin uso
g_fin = src.index('\nendglobals')
cuerpo = src[g_fin:]
quitadas = []
for v in ('Ronda_Icono', 'Arm_Iconos', 'Arm_Icono', 'Arm_Blindaje', 'Bat_Barra', 'Sob_Marco', 'Sob_Barra', 'Dash_Ico',
          'Racha_Caja', 'Racha_Marco', 'Racha_Cara', 'DevTienda_Icono', 'DevTienda_Esfera', 'Mut_Ico', 'Mut_Ico2',
          'JefeBarra_Pieza', 'JefeBarra_Nombre', 'JefeBarra_PiezaB', 'JefeBarra_NombreB', 'JefeBarra_TxB'):
    assert not re.search(r'\b%s\b' % v, cuerpo), v
    g = src[:g_fin]
    g2 = re.sub(r'\n[ \t]*\w+ array %s\b[^\n]*' % v, '', g)
    assert g2 != g, v
    src = g2 + cuerpo
    g_fin = len(g2)
    quitadas.append(v)
src = src[:g_fin] + '\nboolean JefeBarra_HayB = false' + src[g_fin:]
open(sys.argv[2], 'wb').write(src.encode('latin-1'))
print('globales quitadas', len(quitadas))
