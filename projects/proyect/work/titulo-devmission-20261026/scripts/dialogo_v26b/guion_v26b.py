#!/usr/bin/env python3
"""v26b (27/11/2026): segundo juego de diálogo con la zona militar invertida.

Leon: "inviertelo, la derecha sera primero, al completar la tanda de 10 pasamos a la otra que obviamente empezara con
su dialogo". Las razas siguen en su orden (primero no-muertos, luego pingüinos): 0-13 la base amurallada (derecha,
no-muertos), 14-27 el campo (izquierda, pingüinos de Yetix que llegan a por la base), 28-41 el epílogo de v26a.
Tauren (derecha, página par) y Cairne (izquierda, impar), máximo 170 caracteres.
Uso: guion_v26b.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v26b.json, con 'paladin' para el validador).
"""
import importlib.util
import json
import sys
from pathlib import Path

_e = importlib.util.spec_from_file_location('guion_v26a', Path(__file__).resolve().parent.parent / 'dialogo_v26a' / 'guion_v26a.py')
v26a = importlib.util.module_from_spec(_e)
_e.loader.exec_module(v26a)

# Escenario 4: la base amurallada (derecha), con los soldados muertos del campamento.
BASE = [
    ('right', '¿Y esto, anciano? Muros, torres, polvorines, tanques... Parece el patio de juegos de un general con demasiado presupuesto.'),
    ('left', 'Es una base militar. La luz del pozo dorado nos trajo hasta aquí: el rastro de la natilla no acababa en la aldea.'),
    ('right', '¿Militares? ¿De qué ejército? No veo ni una bandera de la Horda ni de la Alianza.'),
    ('left', 'No son de Azeroth. En Tubbyland, los Militares llevan años en guerra con EVO. Cruzaron la grieta persiguiéndolos y levantaron esta base.'),
    ('right', 'Entonces son de los nuestros. ¿Dónde están? Les traigo saludos y... bueno, apetito.'),
    ('left', 'Míralos tú mismo: ahí vienen, arrastrando los pies. EVO les coló raciones de natilla en el comedor. Ni los muertos se libran de Evo.'),
    ('right', '¿Soldados zombis? Al menos ya no piden que les saluden.'),
    ('left', 'En un cadáver, Evo no necesita que el cuerpo viva: lo mueve como un títere. Necrófagos, abominaciones, gárgolas... un batallón que no duerme.'),
    ('right', '¿Y el campo de fuera? Desde la muralla se oye algo... ¿graznar?'),
    ('left', 'Eso es lo peor: algo se acerca por el campo del oeste, y viene a por esta base. Primero la limpiamos; luego salimos a recibirlo.'),
    ('right', 'Una base llena de no-muertos y un campo que grazna. ¿Algo más que deba saber?'),
    ('left', 'Que estos soldados conocen cada pasillo: rodean, flanquean, y sus jefes lanzan a los suyos por encima de los muros. Cada caído deja su muestra.'),
    ('right', 'Muestras de natilla militar. Seguro que sabe a ración de campaña.'),
    ('left', 'Pues no la pruebes. ¡A formar, joven! ¡Adelante!'),
]
# Escenario 5: el campo (izquierda), por donde llegan los pingüinos de Yetix.
CAMPO = [
    ('right', '¡Anciano! ¡Pingüinos! Cientos de pingüinos con casco, hachas y cohetes cruzando el campo. ¿Desde cuándo los pingüinos van a la guerra?'),
    v26a.BASE[1],
    v26a.BASE[2],
    v26a.BASE[3],
    v26a.BASE[4],
    ('left', 'Los manda Yetix: mitad yeti, mitad mal genio, y montado en su bestia. Viene a por la base que acabamos de limpiar.'),
    v26a.BASE[6],
    v26a.BASE[7],
    v26a.BASE[8],
    ('left', 'Porque aún se lo cree. Quiere los tanques de esa base para cruzar la grieta y llevar su ejército de vuelta a Tubbyland, contra los Militares.'),
    v26a.BASE[10],
    v26a.BASE[11],
    v26a.BASE[12],
    v26a.BASE[13],
]
GUIONES = [BASE, CAMPO, v26a.EPILOGO]
assert all(len(g) == 14 for g in GUIONES)
assert all(len(t) <= 170 for g in GUIONES for _, t in g), max((len(t), t) for g in GUIONES for _, t in g)
assert all([s for s, _ in g] == ['right', 'left'] * 7 for g in GUIONES)

if __name__ == '__main__':
    R = sys.argv[1]
    d = json.load(open(R + '/orig.json'))
    d['name'] = 'Zona militar invertida y epílogo tras Yetix (v26b)'
    d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
    d['portraits']['right'].update(model='tauren', name='TAUREN')
    L = [m for g in GUIONES for m in g]
    d['messages'] = [{'id': f'message-{i + 1}', 'speaker': s, 'text': t, 'presentation': 'wide'}
                     for i, (s, t) in enumerate(L)]
    json.dump(d, open(R + '/v26b.json', 'w'), ensure_ascii=False, indent=1)
    print(len(L), 'mensajes')
