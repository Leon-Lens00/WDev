#!/usr/bin/env python3
"""v30d (03/12/2026), sobre v30c: charla tras cada pareja de jefes y voces del Capitán para el Soldado.

Leon: "sale un cuadro blanco con uno negro, en ahi crearas un cuadro, resctangular como ese, el cuadro negro ira el
portrait y arriba ira el nombre del personaje, al terminar el jefe es aparecera arrastrado de la derecha hacia la
izquierda, el portrait cambiara de acuerdo a que personaje hablara, al lado derecho del portrait saldra el texto ...
junto al portrait haciendo animacion de talk, se escribira y sonara el sonido como el dialogo inicial del mapa, con la
diferencia que se saltara solo y esta un poco tiempo al terminarse de escribir ... hablaran relacionado a los jefes
enemigos que se ha derrotado ... podra usarse a los demas personajes ... saldrian 3 veces por wave, al derrotar a
ambos boss ... tambien sonara sonidos de la unidad al empezar el cuadro de dialogo".
"y al militar dale el sonido del Capitan ya que actualmente lleva del fusilero".
- Muertos los dos jefes de una wave (DevJefe_Muere), la charla de ese mapa y wave: 3 frases de 3 personajes (27
  charlas en los 9 mapas). Cuadro 'DCH0' (charla_v30d.py) de 540 × 170 abajo a la derecha, sobre la botonera; entra
  desde la derecha en 0,4 s y sale igual. Retrato de la celda que habla en el hueco negro, nombre arriba, texto a la
  derecha (4 renglones de 40). Habla: Tauren, Cairne, Ivan, Fénix e Invoker con su secuencia; Soldado, Lob, Yetix y
  Shinigami no tienen y se mecen. 30 letras/s con el tecleo del diálogo de llegada, voz del personaje al empezar cada
  frase, 2,2 s de espera y sigue sola. Se oculta con la tienda, el cuadro de resultados o sin HUD (el tiempo sigue).
- Soldado (celda 5): voces de la selección CaptainWhat3, CaptainWarcry1 y CaptainYes2 (antes del Fusilero).
Uso: v30d.py ENTRADA_V30C.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src and 'function Lst_Empezar' in src and 'Chr_' not in src
src = src.replace('\r\n', '\n')


def u8(s):
    return s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, n=1):
    global src
    viejo, nuevo = u8(viejo), u8(nuevo)
    assert src.count(viejo) == n, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def antes(ancla, nuevo):
    cambia(ancla, nuevo + ancla)


# Celdas: 0 Tauren, 1 Cairne, 2 Ivan, 3 Fénix, 4 Invoker, 5 Soldado, 6 Lob, 7 Yetix, 8 Shinigami.
NOM = ['Tauren', 'Cairne', 'Ivan', 'Fénix', 'Invoker', 'Soldado', 'Lob', 'Yetix', 'Shinigami']
COL = [(176, 92, 20), (30, 92, 170), (186, 36, 36), (214, 88, 0), (118, 40, 168), (58, 108, 40), (150, 20, 34),
       (16, 124, 168), (70, 70, 84)]
TA, CA, IV, FX, IN, SO, LO, YE, SH = range(9)

# Por escenario (Esc_Elegido 0..8) y wave 1..3: (celda, frase).
CHARLAS = {
    0: [  # Swamped Temple: Atracador + Lanzasombras mur'gul; Mirmidón + Serpiente alada; Tortuga dragón + Guardia real
        [(TA, '¡Dos peces menos! El atracador quiso robarme el almuerzo y el lanzasombras casi me deja tuerto.'),
         (CA, 'No los subestimes: Evo les dio una fuerza que no es suya. Cada muestra que dejan nos acerca a la cura.'),
         (LO, 'Su sangre sabía a algas... La próxima vez dejadme el primer mordisco.')],
        [(IV, 'La serpiente alada escupía veneno desde el aire. Sin mis rayos aún estaríamos esquivando.'),
         (TA, 'Y el mirmidón con seis brazos... ¡seis! Así cualquiera come con dos manos y le sobran cuatro.'),
         (CA, 'Las nagas guardan el corazón del pantano. Lo que viene es más antiguo y más duro.')],
        [(YE, '¡Uf! Esa tortuga tenía el caparazón más duro que el hielo de mi casa. Me duelen los puños.'),
         (FX, 'Y el guardia real no se rindió hasta que mis llamas le secaron las escamas. El pantano ya respira.'),
         (CA, 'Bien hecho. Las muestras de este lugar bastan. Próxima parada: la Ciudadela.')]],
    1: [  # Ciudadela: Obrero + Sidosa; Tanque + Matias; Maxmaso + Peruano de la Montaña
        [(TA, 'El obrero me lanzó un ladrillo y la otra... prefiero no saber qué me lanzó. ¡Necesito un baño!'),
         (SO, 'Se coordinaban bien para ser civiles. Evo los organiza como a una milicia. Ojo con las esquinas.'),
         (IN, '¿Milicia? Yo lo llamo calentamiento. Ni siquiera tuve que combinar mis esferas.')],
        [(IN, 'Retiro lo dicho. Ese tanque aguantó dos meteoritos y el tal Matias no dejaba de gritar.'),
         (TA, '«¡Música, música!», decían. Yo bailé... esquivando golpes. ¿Eso cuenta como baile?'),
         (SH, 'Sus almas hacían ruido incluso al irse. Esta ciudadela tiene mucha vida... y mucha muerte.')],
        [(CA, 'Maxmaso era el líder y el de la montaña su fuerza. Sin ellos, la Ciudadela queda libre de Evo.'),
         (LO, 'El de la montaña olía a llama y a fiesta. Casi me cae bien... casi.'),
         (TA, '¿Hay algo de comer antes de irnos? Una muestra no llena el estómago, anciano.')]],
    2: [  # Gold Port: Soldado raso + Fusilero; Hechicera + Caballero; Jinete de grifo + Motor de asedio
        [(SO, 'Formación de manual: el raso delante y el fusilero cubriendo. Lástima que les tocara contra mí.'),
         (IV, 'Y aun así cayeron. La gente de este puerto era buena antes de beber la natilla.'),
         (CA, 'Por eso luchamos: para devolverles lo que eran. Su oro servirá para armas.')],
        [(IV, 'La hechicera me lanzó mi propio hechizo de lentitud. Qué falta de originalidad.'),
         (YE, 'El caballero era duro, pero su caballo se asustó de mí. ¡Los caballos siempre se asustan de mí!'),
         (FX, 'Su armadura se fundió con mi fuego. La luz del puerto vuelve a brillar.')],
        [(SO, '¡Objetivos aéreo y blindado neutralizados! El grifo picaba como un caza y el motor rugía como un tanque.'),
         (TA, 'Yo me subí al motor y le arranqué una tuerca. ¿Alguien quiere una tuerca de recuerdo?'),
         (CA, 'La ruta del capitán sigue al norte. Nos esperan la aldea y su pozo.')]],
    3: [  # Village Protectors: Fel Stalker + Felguard; Fallen Witch + Queen of Suffering; Demonio guardián + Vulcanus
        [(SH, 'Demonios... sus almas no van a ningún sitio, vuelven al vacío. Me gustan: no dejan papeleo.'),
         (TA, 'El Fel Stalker me chupó la magia que no tengo. ¡Ja! Ese se quedó con hambre.'),
         (LO, 'El Felguard pegaba como tres orcos. Ni mi frenesí lo frenaba.')],
        [(FX, 'La bruja caída y la reina del sufrimiento... dos llamas oscuras contra una sola llama verdadera.'),
         (SH, 'La reina sufrió hasta el final. Su alma me miró al irse. No le devolví la mirada.'),
         (CA, 'El pozo del sol está cerca. Si cae Vulcanus, su luz señalará el camino.')],
        [(IN, 'Vulcanus, señor de la lava, vencido por un sol que invoqué yo. Apuntadlo en vuestros libros.'),
         (FX, 'La lava no quema a quien renace del fuego. El pozo ya brilla dorado.'),
         (CA, 'Mirad su luz: apunta al mar. El Caribe es nuestro próximo destino.')]],
    6: [  # Costa del Caribe: Cazadora + Dríade; Druida de la Garra + Jinete de hipogrifo; Quimera + Gigante
        [(IN, 'La cazadora lanzaba su guja con buena puntería. Lástima que mi tornado la lanzara a ella.'),
         (YE, 'La dríade me envenenó y ahora todo me sabe a coco. ¡Odio el calor de esta playa!'),
         (IV, 'Los elfos de la noche protegían estas costas. Evo les robó la calma.')],
        [(LO, 'El druida se convirtió en oso. Un oso. Contra un lobo. Gané yo, obviamente.'),
         (SO, 'El jinete de hipogrifo atacaba en picado. Pedí apoyo aéreo... y llegó a tiempo.'),
         (TA, '¿Y ahora qué? ¿Una quimera? Por favor, que no tenga tres bocas que alimentar.')],
        [(TA, '¡Tenía dos cabezas! Y el gigante usaba un árbol de garrote. Un árbol entero, anciano.'),
         (IN, 'Dos bestias, un solo invocador. Mis esferas nunca tuvieron una noche tan productiva.'),
         (CA, 'Las cajas traían un mapa: una base al otro lado del mar. Preparaos para la guerra.')]],
    4: [  # Base militar: Necrófago + Demonio de la cripta; Banshee + Gárgola; Abominación + Wyrm de escarcha
        [(SO, 'Esta base la conozco hangar por hangar. Los necrófagos salían por los conductos de ventilación.'),
         (TA, 'Y el demonio de la cripta escupía bichos. ¡Bichos! Ni siquiera se pueden comer.'),
         (SO, 'Sector A asegurado. Siguiente objetivo: la torre de radio. ¡Cubridme!')],
        [(SO, 'La banshee intentó poseer mi radio. Mala idea: es más vieja que ella y no obedece a nadie.'),
         (SH, 'Una banshee es un alma que se negó a irse. Ahora ya no tiene elección.'),
         (YE, 'La gárgola se quedó de piedra cuando la congelé. Bueno... ya era de piedra.')],
        [(YE, '¡Ese wyrm de escarcha me robó el frío! Nadie congela mejor que yo, que quede claro.'),
         (SO, 'Y la abominación olía peor que el comedor del cuartel. Base recuperada. ¡Buen trabajo, equipo!'),
         (CA, 'Los tanques de esta base nos llevarán al norte, al campo de Yetix.')]],
    5: [  # Campo de Yetix: Comandante Aleta + Sargento Pico; Chamán de la Roca + As del Hielo; Emperador + Yetix
        [(YE, '¡Mi campo! Estos pingüinos eran mis vecinos. El comandante Aleta siempre me robaba el pescado.'),
         (TA, '¿Pingüinos con rango militar? El sargento Pico me picoteó la rodilla tres veces.'),
         (SO, 'Rango falso. Nadie que lleve pajarita es un oficial de verdad.')],
        [(YE, 'El chamán lanzaba rocas y el As del Hielo patinaba como yo... pero peor. Mucho peor.'),
         (FX, 'Mi fuego derritió media pista. Perdón, Yetix.'),
         (YE, 'No pasa nada. Ya la volveré a congelar... cuando hayamos salvado el mundo.')],
        [(YE, '¡¿Un Yetix falso?! Evo me copió, aunque más feo. Y el Emperador le daba órdenes. ¡Qué vergüenza!'),
         (LO, 'Era tu doble y lo hiciste pedazos. Eso sí es tener carácter.'),
         (CA, 'Las tierras heladas quedan libres. Ahora, Zandalar: la selva nos espera.')]],
    7: [  # Selva Zandalari: Arrancacabezas + Lomo de Vela; Curandero + Cuerno Roto; Kodo + Rey Tirano
        [(LO, 'Por fin una selva. El Arrancacabezas pegaba fuerte y el dinosaurio de la vela corría como yo.'),
         (TA, '¿Se puede asar un Lomo de Vela? Si ya se llama lomo, es casi un menú.'),
         (CA, 'Son hermanos de la Horda. Me duele golpearlos, pero Evo no nos deja otra opción.')],
        [(SH, 'El curandero devolvía la vida que yo me llevaba. Discutimos. Gané yo.'),
         (LO, 'Y el Cuerno Roto embestía como una estampida. Me encanta esta caza.'),
         (IV, 'El templo está cerca. Siento su magia vibrar en el aire.')],
        [(LO, '¡El Rey Tirano! Sus fauces eran más grandes que yo. Le aullé a la cara antes de rematarlo.'),
         (TA, 'Y el kodo... lo siento, kodo. No te comeré. Hoy.'),
         (CA, 'La selva está limpia. Las puertas del templo Zandalari se abren ante nosotros.')]],
    8: [  # Templo Zandalari: Arquera alta elfa + Cabeza de Piedra; Mago de sangre + Cuerno Sangriento; Kael'thas + Gran Espinosaurio
        [(IV, 'Una arquera de mi propia sangre. Evo nos ha corrompido a todos, hasta a los más orgullosos.'),
         (YE, 'Y el Cabeza de Piedra me dio un cabezazo. Ahora veo pingüinos dando vueltas.'),
         (FX, 'Mantened el ritmo. El templo late más fuerte a cada paso.')],
        [(IV, 'El mago de sangre usaba mis mismos rayos. Pero Raising Heart no se rinde ante copias.'),
         (IN, 'Copias... yo también vi mis meteoritos en sus manos. Imitadores, todos ellos.'),
         (SH, 'El Cuerno Sangriento corría sin alma. Ya no queda nada que segar en él.')],
        [(IV, 'Kael\'thas... mi príncipe. Que el sol eterno te devuelva la luz que Evo te robó.'),
         (FX, 'Su fénix y el mío se reconocieron. El suyo ya descansa; el mío renacerá.'),
         (CA, 'El corazón del templo está al descubierto. Esto no es el final, hermanos... es el comienzo.')]],
}
ANCHO, FILAS = 40, 4


def renglones(t):
    filas, f = [], ''
    for w in t.split(' '):
        if f and len(f) + 1 + len(w) > ANCHO:
            filas.append(f)
            f = w
        else:
            f = f + ' ' + w if f else w
    filas.append(f)
    assert len(filas) <= FILAS, (len(filas), t)
    return filas + [''] * (FILAS - len(filas))


def jstr(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def mascara(s):
    # Una marca por byte UTF-8: 'x' en los bytes de continuación (no se corta una letra a medias al escribir).
    b = s.encode('utf-8')
    if len(b) == len(s):
        return ''
    return ''.join('x' if 0x80 <= c < 0xC0 else '.' for c in b)


ramas = []
for esc in range(9):
    for w in range(3):
        cuerpo = []
        for i, (c, t) in enumerate(CHARLAS[esc][w]):
            cuerpo.append(f'        set Chr_C[{i}] = {c}\n')
            for k, f in enumerate(renglones(t)):
                cuerpo.append(f'        set Chr_F[{i * 4 + k}] = {jstr(f)}\n')
                cuerpo.append(f'        set Chr_M[{i * 4 + k}] = {jstr(mascara(f))}\n')
        ramas.append((esc * 3 + w, ''.join(cuerpo)))
assert len(ramas) == 27
guion = '// v30d: las 27 charlas (escenario * 3 + wave - 1); 3 frases de 4 renglones de 40 (charla_v30d / v30d.py).\n'
guion += 'function Chr_Guion takes integer g returns nothing\n'
for n, (g, cuerpo) in enumerate(ramas):
    guion += f'    {"if" if n == 0 else "elseif"} g == {g} then\n' + cuerpo
guion += '    endif\nendfunction\n\n'

nombres = ''.join(f'    {"if" if c == 0 else "elseif"} c == {c} then\n        return {jstr(n)}\n' for c, n in enumerate(NOM))
colores = ''.join(f'    {"if" if c == 0 else "elseif"} c == {c} then\n        call JefeTx_Color(ui, t, {r}, {g}, {b})\n'
                  for c, (r, g, b) in enumerate(COL))

# ---- Globals ----
cambia('integer JefePres_NB = 3\n', '''integer JefePres_NB = 3
// v30d: charla tras cada pareja de jefes.
integer Chr_Fase = 0
integer Chr_I = -1
integer Chr_Cel = 0
real Chr_T = 0.
real Chr_X = 620.
real Chr_Cur = 0.
integer Chr_Len = 0
real Chr_RetS = 0.
real Chr_RetD = 405.
timer Chr_Reloj = null
integer array Chr_C
string array Chr_F
string array Chr_M
unit array Chr_Caja
unit array Chr_Ret
integer array Chr_TT
boolean array Chr_Ok
boolean array Chr_Vis
integer array Chr_Visto
''')

# ---- HUD: antes de Premio_Hud (el tick del HUD lo llama con los demás) ----
HUD = '''// v30d: charla tras los jefes. Cuadro 'DCH0' de 540 x 170 abajo a la derecha (centro 1650, 745; entra desde la
// derecha con Chr_X), retrato en el hueco negro, nombre arriba y 4 renglones a la derecha. 5 textos locales sólo
// mientras se ve; el tiempo lo lleva Chr_Tic.
function Chr_Nombre takes integer c returns string
''' + nombres + '''    endif
    return ""
endfunction

function Chr_Color takes integer ui, texttag t, integer c returns nothing
''' + colores + '''    endif
endfunction

// Bytes visibles del renglón k de la frase actual, sin cortar una letra de varios bytes.
function Chr_Corte takes integer k, integer n returns string
    local string f = Chr_F[Chr_I * 4 + k]
    local string m = Chr_M[Chr_I * 4 + k]
    local integer l = StringLength(f)
    if n <= 0 then
        return ""
    elseif n >= l then
        return f
    endif
    if m != "" then
        loop
            exitwhen n >= l or SubString(m, n, n + 1) != "x"
            set n = n + 1
        endloop
    endif
    return SubString(f, 0, n)
endfunction

function Chr_Hud takes integer p, integer cam returns nothing
    local boolean shown
    local integer k = 0
    local integer n
    local real x
    local real bob = 0.
    local real s = 0.
    if Chr_Fase == 0 and not Chr_Vis[p] then
        return
    endif
    if not Chr_Ok[p] then
        set Chr_Caja[p] = Punt_Pieza(p, 540. * 425. / 400., 170. * 425. / 400., 'DCH0')
        loop
            exitwhen k > 4
            set Chr_TT[p * 5 + k] = s__UIText_createEx(Player(p), 0., 0., 1.)
            call Racha_TTQuitar(Chr_TT[p * 5 + k])
            set k = k + 1
        endloop
        set Chr_Vis[p] = false
        set Chr_Ok[p] = true
    endif
    set shown = Chr_Fase != 0 and Chr_I >= 0 and Punt_T < 0. and HealthBars__Visible and Game_On[p] and not Shop_Open[p] and not Cua_Open[p]
    if shown != Chr_Vis[p] then
        set Chr_Vis[p] = shown
        set k = 0
        loop
            exitwhen k > 4
            if shown then
                call Racha_TTCrear(p, Chr_TT[p * 5 + k])
            else
                call s__UIText_show(Chr_TT[p * 5 + k], false, cam)
                call Racha_TTQuitar(Chr_TT[p * 5 + k])
            endif
            set k = k + 1
        endloop
        set Chr_Visto[p] = -1
    endif
    call Hud_Ver(Chr_Caja[p], shown)
    if shown and Chr_Ret[p] != null then
        set s = Chr_RetS
    endif
    if GetLocalPlayer() == Player(p) and Chr_Ret[p] != null then
        call SetUnitScale(Chr_Ret[p], s, s, s)
    endif
    if not shown then
        return
    endif
    set x = Chr_X
    // Los que no tienen secuencia de habla se mecen mientras se escribe.
    if Chr_Fase == 2 and Chr_Cel >= 5 then
        set bob = 3. * Sin(Chr_T * 14.)
    endif
    call HealthBars__Place(Chr_Caja[p], cam, 1650. + x, 745., 425.)
    if Chr_Ret[p] != null then
        call HealthBars__Place(Chr_Ret[p], cam, 1463. + x, 760. + bob, Chr_RetD)
    endif
    set n = R2I(Chr_Cur)
    if Chr_Visto[p] != Chr_I * 10000 + n then
        set Chr_Visto[p] = Chr_I * 10000 + n
        call JefeTx_Texto(Chr_TT[p * 5], s__UIText_text[Chr_TT[p * 5]], Chr_Nombre(Chr_Cel), 0.022)
        call Chr_Color(Chr_TT[p * 5], s__UIText_text[Chr_TT[p * 5]], Chr_Cel)
        set k = 0
        loop
            exitwhen k > 3
            call JefeTx_Texto(Chr_TT[p * 5 + 1 + k], s__UIText_text[Chr_TT[p * 5 + 1 + k]], Chr_Corte(k, n), 0.018)
            call JefeTx_Color(Chr_TT[p * 5 + 1 + k], s__UIText_text[Chr_TT[p * 5 + 1 + k]], 30, 30, 36)
            set n = n - StringLength(Chr_F[Chr_I * 4 + k])
            set k = k + 1
        endloop
    endif
    call s__UIText_show(Chr_TT[p * 5], true, cam)
    call Punt_Pos(Chr_TT[p * 5], 1398. + x, 677., 0.022)
    set k = 0
    loop
        exitwhen k > 3
        call s__UIText_show(Chr_TT[p * 5 + 1 + k], true, cam)
        call Punt_Pos(Chr_TT[p * 5 + 1 + k], 1544. + x, 712. + 26. * k, 0.018)
        set k = k + 1
    endloop
endfunction

'''
antes('// v25d: panel del premio del jefe: sube desde abajo', HUD)
cambia('            call Premio_Hud(p , cam)\n', '            call Premio_Hud(p , cam)\n            call Chr_Hud(p , cam)\n')

# ---- Tiempo, retratos y sonidos: antes de Etapa_Montar ----
TIC = guion + '''// v30d: retrato de la frase i para cada jugador (oculto a escala 0; Chr_Hud lo enseña a su dueño).
function Chr_Retratos takes nothing returns nothing
    local integer p = 0
    local integer id = Lst_RetId(Chr_Cel)
    local unit u
    set Chr_RetD = Ret_Prof(Chr_Cel)
    // 118 px de alto (como Ret_Pon: 21,4 de alto a escala 1).
    set Chr_RetS = 118. * (0.302 / 387.73819261) * Chr_RetD / 21.4
    loop
        exitwhen p > 11
        if Chr_Ret[p] != null then
            call RemoveUnit(Chr_Ret[p])
            set Chr_Ret[p] = null
        endif
        if Game_On[p] and p < 8 then
            set u = CreateUnit(CAMERA_DUMMY_PLAYER, id, 0., 0., 270.)
            call UnitAddAbility(u, s__Interface_DESTROYER_FORM_ID)
            call UnitRemoveAbility(u, s__Interface_DESTROYER_FORM_ID)
            call UnitAddAbility(u, s__Interface_LOCUST_ID)
            call UnitRemoveAbility(u, s__Interface_LOCUST_ID)
            call SetUnitInvulnerable(u, true)
            call SetUnitScale(u, 0., 0., 0.)
            set Chr_Ret[p] = u
        endif
        set p = p + 1
    endloop
    set u = null
endfunction

// Habla (true) o reposo de los retratos que tienen secuencia: Tauren 4/1, Cairne a Invoker 1/0.
function Chr_Anim takes boolean habla returns nothing
    local integer p = 0
    local integer a = 0
    if Chr_Cel == 0 then
        set a = DIALOGUE_RIGHT_IDLE
        if habla then
            set a = DIALOGUE_RIGHT_TALK
        endif
    elseif Chr_Cel <= 4 and habla then
        set a = 1
    endif
    loop
        exitwhen p > 11
        if Chr_Ret[p] != null then
            call SetUnitAnimationByIndex(Chr_Ret[p], a)
        endif
        set p = p + 1
    endloop
endfunction

function Chr_Frase takes integer i returns nothing
    local integer k = 0
    set Chr_I = i
    set Chr_Cel = Chr_C[i]
    set Chr_Cur = 0.
    set Chr_T = 0.
    set Chr_Len = 0
    loop
        exitwhen k > 3
        set Chr_Len = Chr_Len + StringLength(Chr_F[i * 4 + k])
        set k = k + 1
    endloop
    call Chr_Retratos()
    call Chr_Anim(true)
    // Voz de la unidad al empezar cada frase (las 3 de la selección, por turno).
    call StopSound(Hero_Voice[Chr_Cel * 3 + ModuloInteger(i + 1, 3)], false, false)
    call StartSound(Hero_Voice[Chr_Cel * 3 + ModuloInteger(i + 1, 3)])
    set Chr_Fase = 2
endfunction

function Chr_Parar takes nothing returns nothing
    local integer p = 0
    set Chr_Fase = 0
    set Chr_I = -1
    set Chr_X = 620.
    if Chr_Reloj != null then
        call PauseTimer(Chr_Reloj)
    endif
    call Dlg_Teclear(false)
    loop
        exitwhen p > 11
        if Chr_Ret[p] != null then
            call RemoveUnit(Chr_Ret[p])
            set Chr_Ret[p] = null
        endif
        set p = p + 1
    endloop
endfunction

// Cada 0,02 s: entra (0,4 s), escribe a 30 letras/s, espera 2,2 s, la frase siguiente y sale (0,4 s).
function Chr_Tic takes nothing returns nothing
    local real a
    set Chr_T = Chr_T + 0.02
    if Chr_Fase == 1 then
        set a = RMinBJ(1., Chr_T / 0.4)
        set Chr_X = 620. * (1. - a) * (1. - a) * (1. - a)
        if a >= 1. then
            call Chr_Frase(0)
        endif
    elseif Chr_Fase == 2 then
        set Chr_Cur = Chr_Cur + 0.6
        if Chr_Cur >= Chr_Len then
            set Chr_Cur = Chr_Len
            set Chr_Fase = 3
            set Chr_T = 0.
            call Chr_Anim(false)
        endif
    elseif Chr_Fase == 3 then
        if Chr_T >= 2.2 then
            if Chr_I >= 2 then
                set Chr_Fase = 4
                set Chr_T = 0.
            else
                call Chr_Frase(Chr_I + 1)
            endif
        endif
    elseif Chr_Fase == 4 then
        set a = RMinBJ(1., Chr_T / 0.4)
        set Chr_X = 620. * a * a
        if a >= 1. then
            call Chr_Parar()
            return
        endif
    endif
    call Dlg_Teclear(Chr_Fase == 2)
endfunction

// Desde DevJefe_Muere (por nombre), muertos los dos jefes de la wave.
function Chr_Empezar takes nothing returns nothing
    call Chr_Parar()
    call Chr_Guion(IMinBJ(8, IMaxBJ(0, Esc_Elegido)) * 3 + Ola_W() - 1)
    set Chr_Fase = 1
    set Chr_T = 0.
    set Chr_X = 620.
    set Chr_I = 0
    set Chr_Cel = Chr_C[0]
    set Chr_Cur = 0.
    call Dlg_Sonidos()
    call SetSoundVolume(Dlg_SndAbrir, 110)
    call StartSound(Dlg_SndAbrir)
    if Chr_Reloj == null then
        set Chr_Reloj = CreateTimer()
    endif
    call TimerStart(Chr_Reloj, 0.02, true, function Chr_Tic)
endfunction

'''
antes('function Etapa_Montar takes nothing returns nothing\n', TIC)
cambia('''        if Ola_JefesMuertos >= 2 then
            call Luz_JefeFin()
            call ExecuteFunc("Ola_Siguiente")
''', '''        if Ola_JefesMuertos >= 2 then
            call Luz_JefeFin()
            // v30d: charla de los personajes sobre los jefes de esta wave (antes de que Ola_Siguiente suba la wave).
            if Rush_Modo then
                call ExecuteFunc("Chr_Empezar")
            endif
            call ExecuteFunc("Ola_Siguiente")
''')
# Fin de mapa: fuera la charla si seguía.
cambia('''function Lst_Empezar takes nothing returns nothing
    set Lst_On = true
''', '''function Lst_Empezar takes nothing returns nothing
    set Lst_On = true
    call ExecuteFunc("Chr_Parar")
''')

# ---- Soldado: voces del Capitán ----
cambia('''    call Hero_NewVoice(15, "Units\\\\Human\\\\Rifleman\\\\RiflemanReady1.wav", 1321)
    call Hero_NewVoice(16, "Units\\\\Human\\\\Rifleman\\\\RiflemanYesAttack1.wav", 794)
    call Hero_NewVoice(17, "Units\\\\Human\\\\Rifleman\\\\RiflemanWhat1.wav", 877)
''', '''    // v30d: el Soldado con las voces del Capitán (Units\\\\Human\\\\TheCaptain; duraciones medidas en War3x.mpq).
    call Hero_NewVoice(15, "Units\\\\Human\\\\TheCaptain\\\\CaptainWhat3.wav", 1161)
    call Hero_NewVoice(16, "Units\\\\Human\\\\TheCaptain\\\\CaptainWarcry1.wav", 1102)
    call Hero_NewVoice(17, "Units\\\\Human\\\\TheCaptain\\\\CaptainYes2.wav", 1210)
''')

Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v30d listo')
