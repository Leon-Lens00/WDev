#!/usr/bin/env python3
"""v26k (27/11/2026): segundo juego de diálogo con la Costa del Caribe tras VP.

Leon: "despues de VP y ajusta todos los lores tambien con eso, y menciones de Evo". Orden nuevo: Swamped, Ciudadela,
Gold Port, VP, Costa del Caribe, base militar, campo de Yetix y epílogo. Cambia:
- Caribe (42-55): se llega en barco desde la aldea siguiendo la luz del pozo dorado; aquí se conoce a los Militares
  (su transporte derribado en la playa, sus cajas y el mapa de su base al otro lado del mar).
- Base militar (0-13): se llega en su transporte reparado; los Militares ya se conocen.
- Epílogo (28-41): las muestras incluyen elfos.
El campo de Yetix (14-27) sigue igual. Tauren a la derecha (página par), Cairne a la izquierda, máx. 170.
Uso: guion_v26k.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v26k.json)
"""
import importlib.util
import json
import sys
from pathlib import Path

_e = importlib.util.spec_from_file_location('guion_v26b', Path(__file__).resolve().parent.parent / 'dialogo_v26b' / 'guion_v26b.py')
v26b = importlib.util.module_from_spec(_e)
_e.loader.exec_module(v26b)

BASE = list(v26b.BASE)
BASE[1] = ('left', 'Es la base de los Militares. Su transporte, ya reparado, nos trajo desde la Costa del Caribe: el rastro de la natilla seguía hasta aquí.')
BASE[2] = ('right', '¿Y los Militares de la base? Esperaba una banda de música y un banquete de bienvenida.')
BASE[3] = ('left', 'Llevan años en guerra con EVO. Tras cruzar la grieta levantaron esta base para cazarlos desde Azeroth. Demasiado silencio para un cuartel.')
BASE[4] = ('right', 'Seguro que están comiendo. Les traigo saludos y... bueno, apetito.')

EPILOGO = list(v26b.GUIONES[2])
EPILOGO[1] = ('left', 'Todavía no, joven. Mira las muestras: nagas, peruanos, humanos, demonios, elfos, soldados muertos y pingüinos. Evo no es igual en ninguno.')

CARIBE = [
    ('right', '¿Anciano? ¿Seguimos vivos? El barco que tomamos tras la aldea se hundió más rápido que mi cena de anoche. ¿Dónde hemos caído?'),
    ('left', 'En la Costa del Caribe, isla de Eurica. La luz del pozo dorado señalaba aquí. Nos hundieron desde la orilla... y mira esos ojos verdes.'),
    ('right', '¿Elfos de la noche? Si los elfos sólo comen bayas y hojitas. Como yo, que sólo como hierba.'),
    ('left', 'Eso dijiste del pastel de la feria. Esta isla vive de turistas: cinco monumentos, del faro de Gálata al Coliseo del Titán.'),
    ('right', 'Déjame adivinar: un dulce típico de la isla, receta secreta, con tres letras en el envoltorio.'),
    ('left', 'E-V-O, en cada caja del puerto. Lo vendían como recuerdo. Los elfos lo probaron en sus fiestas de luna, y Evo los hizo rápidos y silenciosos.'),
    ('right', '¿Elfos que no se oyen venir? Genial. ¿Y ese trasto de metal humeando en la playa? No es de ningún barco que yo conozca.'),
    ('left', 'Es un transporte de los Militares, soldados de Tubbyland en guerra con EVO. Cruzaron la grieta persiguiéndolos, y los elfos también los derribaron.'),
    ('right', 'Entonces son de los nuestros. ¿Y ese cielo raro sobre el mar? ¿Va a llover natilla?'),
    ('left', 'Tormentas de radiación: el clima de esta isla nunca fue normal. Pero éstas huelen a Typhon, el gemelo de la tormenta. Alguien las llama.'),
    ('right', '¿Una tormenta con motosierra? Prefiero el granizo: al menos se puede chupar. ¿Y qué llevaba el transporte?'),
    ('left', 'Cajas: bebida, medicinas, fuego y munición; el oro de las muestras las abre. Y un mapa: los Militares tienen una base al otro lado del mar.'),
    ('right', 'Pues a vaciarles la barriga a los elfos, mi especialidad. Luego reparamos el transporte y, de paso, un baño en la playa.'),
    ('left', 'Vienen por tandas y sus jefes lanzan a los suyos desde los acantilados. Y nada de lavarte los cuernos en el mar. ¡Adelante!'),
]
GUIONES = [BASE, v26b.CAMPO, EPILOGO, CARIBE]
assert all(len(g) == 14 for g in GUIONES)
assert all(len(t) <= 170 for g in GUIONES for _, t in g), max((len(t), t) for g in GUIONES for _, t in g)
assert all([s for s, _ in g] == ['right', 'left'] * 7 for g in GUIONES)

if __name__ == '__main__':
    R = sys.argv[1]
    d = json.load(open(R + '/orig.json'))
    d['name'] = 'Costa del Caribe tras VP, zona militar y epílogo (v26k)'
    d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
    d['portraits']['right'].update(model='tauren', name='TAUREN')
    L = [m for g in GUIONES for m in g]
    d['messages'] = [{'id': f'message-{i + 1}', 'speaker': s, 'text': t, 'presentation': 'wide'}
                     for i, (s, t) in enumerate(L)]
    json.dump(d, open(R + '/v26k.json', 'w'), ensure_ascii=False, indent=1)
    print(len(L), 'mensajes; el más largo', max(len(t) for _, t in L))
