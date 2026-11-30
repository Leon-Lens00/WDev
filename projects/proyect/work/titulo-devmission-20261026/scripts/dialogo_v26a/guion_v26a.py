#!/usr/bin/env python3
"""v26a (27/11/2026): diálogos de la zona militar (Toys) y nuevo epílogo tras Yetix.

Leon: "el mapa en tipo zona militar y pinguinos kcheros la invadieron, comandados por alguien llamado Yetix, los
pinguinos fueron infectados y estan asi, te dejo a realizar todos el detalle de los dialogos para este mapa, como
contiene dos apartados vamos hacer dos waves ahi con dialogo, en la primera muertos vivientes y la segundo agregaremos
a los pinguinos".

Los 98 mensajes no caben en un solo juego de datos (story.mjs: 8190 prefijos Classic como mucho; 80 mensajes). El
primero (v25x, páginas 0-69) queda tal cual en el j; éste es el segundo, que v26a.py carga al llegar a la zona militar:
0-13 campo (no-muertos), 14-27 base de Yetix (pingüinos) y 28-41 el epílogo, que ahora va tras Yetix. Lore (skills/claude/mapa-dev-mission/references/lore-infeccion-evo.md): se usa por fin el conflicto
Militares contra Evolucionistas de DAU, la fábrica militar y la Base Helada (Frost Base); Yetix es nuestro.
Tauren (derecha, página par) y Cairne (izquierda, impar), máximo 170 caracteres.
Uso: guion_v26a.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v26a.json, con 'paladin' para el validador).
"""
import json
import sys

# Epílogo: tras la última tanda de la base de Yetix (antes de la victoria).
EPILOGO = [
    ('right', '¡Yetix ha caído y sus pingüinos se rinden! Dos hasta me pidieron el número... ¿Ya estamos curados? ¿Puedo volver a comer postre?'),
    ('left', 'Todavía no, joven. Mira las muestras: nagas, peruanos, humanos, demonios, soldados muertos y pingüinos. Evo no es igual en ninguno.'),
    ('right', '¿Una natilla con gustos? A los nagas les sabía a escamas y a los pingüinos a pescado congelado.'),
    ('left', 'Cambia para vivir en cada cuerpo, hasta en los muertos. Por eso salían élites y jefes: cada caído le enseñaba algo. Se entrena con nosotros.'),
    ('right', 'Entonces cada vez que matábamos a uno... ¿le dábamos clases gratis?'),
    ('left', 'Y él a nosotros. Con la luz del Pozo del Sol y estas muestras se ve lo que busca EVO: una natilla que ninguna cura pueda alcanzar.'),
    ('right', 'Vulcanus y Yetix también la querían. ¿Trabajaban con ellos?'),
    ('left', 'Eran sus clientes. EVO vende a quien pague: capitanes, señores del fuego, guardianes de la nieve. La grieta es su ruta de comercio.'),
    ('right', 'O sea, que hemos tumbado a los clientes pero no a la tienda.'),
    ('left', 'Exacto. Los Militares que quedan en Tubbyland conocen la vieja fábrica de natilla de EVO, y a los gemelos de la tormenta, Typhon y Pazuzu.'),
    ('right', '¿Gemelos de la tormenta? Ya puestos, que traigan paraguas. Yo me llevo un tanque.'),
    ('left', 'Con estas muestras haremos la primera cura. Luego cruzaremos la grieta con los Militares para cerrarla desde el otro lado.'),
    ('right', 'Vale. Pero si encuentro la aspiradora esa, Noo-Noo, me la quedo. La base militar está hecha un desastre.'),
    ('left', 'Primero la cura y luego la limpieza. Descansa, joven: hoy Azeroth ha ganado.'),
]
# Escenario 4: el campo de la zona militar, con no-muertos (los soldados del campamento).
CAMPO = [
    ('right', '¿Y esto, anciano? Muros, torres, polvorines, tanques... Parece el patio de juegos de un general con demasiado presupuesto.'),
    ('left', 'Es una zona militar. La luz del pozo dorado nos trajo hasta aquí: el rastro de la natilla no acababa en la aldea.'),
    ('right', '¿Militares? ¿De qué ejército? No veo ni una bandera de la Horda ni de la Alianza.'),
    ('left', 'No son de Azeroth. En Tubbyland, los Militares llevan años en guerra con EVO. Cruzaron la grieta persiguiéndolos y levantaron esta base.'),
    ('right', 'Entonces son de los nuestros. ¿Dónde están? Les traigo saludos y... bueno, apetito.'),
    ('left', 'Míralos tú mismo: ahí vienen, arrastrando los pies. EVO les dejó raciones de natilla en el campamento. Ni los muertos se libran de Evo.'),
    ('right', '¿Soldados zombis? Al menos ya no piden que les saluden.'),
    ('left', 'En un cadáver, Evo no necesita que el cuerpo viva: lo mueve como un títere. Necrófagos, abominaciones, gárgolas... un batallón que no duerme.'),
    ('right', '¿Y la base amurallada del este? Se ven luces y se oye... ¿graznar?'),
    ('left', 'Eso es lo peor: la fábrica militar ya tiene otro dueño. Primero limpiamos el campo; luego entramos en la base.'),
    ('right', 'Un campo lleno de no-muertos y una base que grazna. ¿Algo más que deba saber?'),
    ('left', 'Que estos soldados conocen el terreno: rodean, flanquean, y sus jefes lanzan a los suyos por encima de los muros. Cada caído deja su muestra.'),
    ('right', 'Muestras de natilla militar. Seguro que sabe a ración de campaña.'),
    ('left', 'Pues no la pruebes. ¡A formar, joven! ¡Adelante!'),
]
# Escenario 5: la base amurallada, tomada por los pingüinos de Yetix.
BASE = [
    ('right', '¡Anciano! ¡Pingüinos! Cientos de pingüinos con casco, hachas y cohetes. ¿Desde cuándo los pingüinos van a la guerra?'),
    ('left', 'Desde que probaron la natilla. Vienen de la Base Helada, un puesto militar de Tubbyland en la nieve. EVO les vendió su receta para el frío.'),
    ('right', '¿Y por qué guiñan el ojo y tiran besos a todo lo que se mueve? Hasta a mí me silbaron.'),
    ('left', 'Evo se les subió a la cabeza: son pingüinos kcheros. Coquetean con su presa antes de picotearla. No te dejes halagar.'),
    ('right', 'Tarde. Uno me dijo que tengo unos cuernos preciosos.'),
    ('left', 'Los manda Yetix: mitad yeti, mitad mal genio, y montado en su bestia. Él les abrió las puertas de la fábrica militar.'),
    ('right', '¿Yetix? Suena a marca de helado. ¿Es de EVO?'),
    ('left', 'Era el guardián de la Base Helada. EVO le prometió que la natilla haría eternos a sus pingüinos, y que el calor nunca los derretiría. Mintió.'),
    ('right', 'Otro cliente estafado. ¿Y por qué pelea contra nosotros?'),
    ('left', 'Porque aún se lo cree. Quiere los tanques de esta base para cruzar la grieta y llevar su ejército de vuelta a Tubbyland, contra los Militares.'),
    ('right', 'Pingüinos en tanques... Eso ya no es una guerra, es un desfile.'),
    ('left', 'Un desfile con natilla para todos. Vendrán en tandas: obreros, hacheros, tiradores, arañas, magos de roca, voladores y grandotes.'),
    ('right', 'Y al final, Yetix en persona. Le pediré un cucurucho antes de tumbarlo.'),
    ('left', 'Y nada de adoptar un pingüino de mascota. ¡Adelante!'),
]
GUIONES = [CAMPO, BASE, EPILOGO]
assert all(len(g) == 14 for g in GUIONES)
assert all(len(t) <= 170 for g in GUIONES for _, t in g), max((len(t), t) for g in GUIONES for _, t in g)
assert all([s for s, _ in g] == ['right', 'left'] * 7 for g in GUIONES)

if __name__ == '__main__':
    R = sys.argv[1]
    d = json.load(open(R + '/orig.json'))
    d['name'] = 'Zona militar y epílogo tras Yetix (v26a)'
    d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
    d['portraits']['right'].update(model='tauren', name='TAUREN')
    L = [m for g in GUIONES for m in g]
    d['messages'] = [{'id': f'message-{i + 1}', 'speaker': s, 'text': t, 'presentation': 'wide'}
                     for i, (s, t) in enumerate(L)]
    json.dump(d, open(R + '/v26a.json', 'w'), ensure_ascii=False, indent=1)
    print(len(L), 'mensajes')
