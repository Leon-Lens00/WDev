#!/usr/bin/env python3
"""v26m (27/11/2026): el templo Zandalari como destino de toda la historia.

Leon: "con eso ajustaras el lore, desde el inicio se hablara de ir a un templo que es ese, ... para poder llegar al
ultimo que sera ese de templo que tiene un alto poder que hay que detener, y que al completarlo no se todo, apenas sera
el comienzo".
Orden: Swamped, Ciudadela, Gold Port, VP, Caribe, base militar, campo de Yetix, selva Zandalari (7, orcos), templo
Zandalari (8, elfos de sangre) y epílogo.
- Primer juego (v25x, 70 páginas): Swamped presenta el templo de las visiones de Cairne; Ciudadela, Gold Port y VP lo
  nombran (el capitán va a Zandalar, el pozo dorado señala el camino).
- Segundo juego (v26k, 56): el mapa del Caribe marca Zandalar; los tanques de la base llevan allí. Su epílogo (28-41)
  queda sin usar.
- Tercer juego, nuevo (42): 0-13 selva, 14-27 templo, 28-41 epílogo (no es el final, es el comienzo).
Tauren a la derecha (página par), Cairne a la izquierda (impar), máx. 170.
Uso: guion_v26m.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v26m-1.json, v26m-2.json y v26m-3.json)
"""
import importlib.util
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parent.parent


def carga(nombre):
    e = importlib.util.spec_from_file_location(nombre, D / f'dialogo_{nombre[6:]}' / f'{nombre}.py')
    m = importlib.util.module_from_spec(e)
    e.loader.exec_module(m)
    return m


v25x, v26k = carga('guion_v25x'), carga('guion_v26k')

# ---------- primer juego ----------
PANTANO = list(v25x.PANTANO)
PANTANO[9] = ('left', 'Con muestras de natilla infectada se hace la cura. Y los espíritus me muestran algo más: un templo troll en Zandalar, donde late lo que alimenta la grieta.')
PANTANO[10] = ('right', 'Un templo lejano... Pues muestras primero y luego el templo. O sea, vaciarles la barriga: mi especialidad.')
CIUDADELA = list(v25x.CIUDADELA)
CIUDADELA[13] = ('left', '¡Que los ancestros nos guíen hasta ese templo!')
PUERTO = list(v25x.PUERTO)
PUERTO[11] = ('left', 'El oro es para armas y mejoras. Cada humano deja su muestra, y la ruta del capitán acaba donde mis visiones: en Zandalar.')
ALDEA = list(v25x.ALDEA)
ALDEA[11] = ('left', 'Y al final, Vulcanus con sus demonios de lava, junto al pozo. Si cae, el pozo brillará dorado y su luz señalará el camino al templo.')
UNO = [PANTANO, CIUDADELA, PUERTO, ALDEA, v25x.EPILOGO]

# ---------- segundo juego ----------
BASE, CAMPO, EPI2, CARIBE = (list(g) for g in v26k.GUIONES)
CARIBE[11] = ('left', 'Cajas: bebida, medicinas, fuego y munición; el oro de las muestras las abre. Y un mapa: su base al otro lado del mar... y Zandalar en rojo.')
CAMPO[13] = ('left', 'Y nada de adoptar un pingüino de mascota. Con los tanques de esta base llegaremos a Zandalar. ¡Adelante!')
DOS = [BASE, CAMPO, EPI2, CARIBE]

# ---------- tercer juego ----------
SELVA = [
    ('right', '¡Por fin, Zandalar! Anciano, en esta selva hay mariposas del tamaño de mi cabeza. ¿Se comen?'),
    ('left', 'Ni lo pienses. Al fondo de esta selva está el templo de mis visiones. Desde allí late el poder que mantiene abierta la grieta.'),
    ('right', '¿Y esos tambores? Suenan a fiesta. ¿Nos han invitado?'),
    ('left', 'Son orcos y trolls de la Horda, acampados para proteger a los Zandalari. EVO les dejó barriles de natilla como tributo.'),
    ('right', '¿Orcos con natilla? Ahora entiendo por qué gruñen más de lo normal. Yo también gruño antes de comer.'),
    ('left', 'Evo los vuelve sordos al dolor: un grunt infectado sigue avanzando con tres flechas en la espalda. No dejes que te rodeen.'),
    ('right', '¿Y qué hay en ese templo? ¿Un tesoro troll? ¿Un banquete?'),
    ('left', 'Un altar de los loa, los dioses troll. EVO lo usa para alimentar a Evo con su poder. Si lo logra, Evo dejará de ser un virus: será un dios.'),
    ('right', '¿Un dios de natilla? Ése sí me lo como entero... con permiso de los loa.'),
    ('left', 'Ni con permiso. Primero, la selva: los orcos cierran el camino. Cuando caigan sus jefes, el sendero al templo quedará libre.'),
    ('right', 'Orcos, trolls, chamanes, lobos... ¿Algo más que deba saber?'),
    ('left', 'Que esta selva es muy vieja: algo grande camina entre los árboles y hace temblar el suelo. Evo también ha probado su sangre.'),
    ('right', '¿Algo grande? Espero que sea herbívoro. Como yo.'),
    ('left', 'Eso dijiste del pastel de la feria. ¡Por los ancestros, adelante!'),
]
TEMPLO = [
    ('right', 'El templo, anciano. Escaleras, estatuas, serpientes de piedra... y un zumbido que me revuelve el estómago. Y no es hambre.'),
    ('left', 'Es el poder del altar. EVO ya empezó el ritual: la grieta se abre más con cada latido. Hay que detenerlo antes de que termine.'),
    ('right', '¿Y esos elfos de pelo dorado en la entrada? ¿Son guías turísticos?'),
    ('left', 'Elfos de sangre. Viven hambrientos de magia, y el altar es un banquete. EVO les prometió su poder a cambio de cuidar el ritual.'),
    ('right', '¿Elfos hambrientos? Por fin alguien que me entiende.'),
    ('left', 'Con Evo dentro, su hambre nunca se calma: beben magia y natilla a la vez. Sus hechiceros son lo peor; derríbalos primero.'),
    ('right', '¿Y quién dirige el ritual? ¿El del emblema de tres letras?'),
    ('left', 'Un sacerdote de EVO, junto al altar. Mientras quede uno de los suyos en pie, el ritual sigue. Cada caído lo debilita.'),
    ('right', 'Entonces cada elfo que cae es un latido menos. Me gusta esta cuenta.'),
    ('left', 'Y cada muestra que suelten servirá para la cura. Este templo guarda el origen de Evo y la forma de pararlo.'),
    ('right', 'Después de esto, ¿vacaciones? Conozco una playa en el Caribe... sin elfos.'),
    ('left', 'Primero el altar. Sus jefes lanzarán a los suyos escaleras abajo. Mantente lejos del borde y cerca de mí.'),
    ('right', 'Lejos del borde, cerca de ti y lejos de la natilla. Entendido.'),
    ('left', 'Por todos los que cayeron desde el pantano. ¡Adelante, joven!'),
]
EPILOGO = [
    ('right', '¡El altar se apagó! Se acabó el zumbido. ¿Ganamos? ¿Ya puedo volver a comer postre?'),
    ('left', 'Detuvimos el ritual, joven. Mira las muestras: nagas, peruanos, humanos, demonios, elfos, muertos, pingüinos, orcos y elfos de sangre.'),
    ('right', 'Toda una carta de postres. ¿Y ya está? ¿Evo se acabó?'),
    ('left', 'No. El altar no creaba el poder: lo recibía. Algo al otro lado de la grieta lo alimentaba, y al cortarlo... ha notado que existimos.'),
    ('right', '¿Notado? ¿Como cuando me pillan comiendo antes de la cena?'),
    ('left', 'Peor. El sacerdote de EVO, antes de caer, gritó un nombre: Typhon, el gemelo de la tormenta. EVO sólo era su mensajero.'),
    ('right', '¿El de las tormentas del Caribe? ¿El de la motosierra?'),
    ('left', 'El mismo, y donde va Typhon va Pazuzu. Azeroth era su campo de pruebas: la natilla se probaba en cada pueblo para su verdadero ejército.'),
    ('right', 'O sea, que tumbamos la tienda... y la tienda era una sucursal.'),
    ('left', 'Exacto. Con estas muestras haremos la primera cura, pero no basta: hay que cruzar la grieta y llegar a la vieja fábrica de natilla.'),
    ('right', '¿A Tubbyland? ¿Donde todo empezó con una aspiradora?'),
    ('left', 'Con los Militares, sus tanques y todo lo aprendido. Esto no ha sido el final, joven: apenas es el comienzo.'),
    ('right', 'Entonces me llevo provisiones. Y si veo a Noo-Noo, esta vez sí la enchufo... para aspirar natilla.'),
    ('left', 'Primero descansa. Hoy Azeroth respira; mañana, Tubbyland.'),
]
TRES = [SELVA, TEMPLO, EPILOGO]
JUEGOS = {1: (UNO, 'Llegada por escenario con el templo de Zandalar (v26m, primer juego)'),
          2: (DOS, 'Zona militar, Yetix y Caribe camino de Zandalar (v26m, segundo juego)'),
          3: (TRES, 'Selva y templo Zandalari y epílogo del comienzo (v26m, tercer juego)')}
for gs, _ in JUEGOS.values():
    assert all(len(g) == 14 for g in gs)
    assert all(len(t) <= 170 for g in gs for _, t in g), max((len(t), t) for g in gs for _, t in g)
    assert all([s for s, _ in g] == ['right', 'left'] * 7 for g in gs)

if __name__ == '__main__':
    R = sys.argv[1]
    for k, (gs, nombre) in JUEGOS.items():
        d = json.load(open(R + '/orig.json'))
        d['name'] = nombre
        d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
        d['portraits']['right'].update(model='tauren', name='TAUREN')
        L = [m for g in gs for m in g]
        d['messages'] = [{'id': f'message-{i + 1}', 'speaker': s, 'text': t, 'presentation': 'wide'}
                         for i, (s, t) in enumerate(L)]
        json.dump(d, open(f'{R}/v26m-{k}.json', 'w'), ensure_ascii=False, indent=1)
        print(k, len(L), 'mensajes; el más largo', max(len(t) for _, t in L))
