#!/usr/bin/env python3
"""v26g (27/11/2026): segundo juego de diálogo con la Costa del Caribe (escenario 6, elfos de la noche) en 42-55.

Leon: "agregale el dialogo o creale, tienes el mapa original para tomar su descripcion o historia para fusionarla con la
nuestra de infeccion". Del original (Eurica: The Caribbean v1.10.2x, de Strydhaizer, war3map.wts): la isla de Eurica,
los bárbaros del Caribe que derriban el transporte del superviviente, los cinco monumentos que viven del turismo (faro
de Gálata, Coliseo del Titán, torre De Valkemiere, puente de la Caravana, molino Magnus Aquila), las tormentas de
radiación de un clima "anormal", el hambre y las cajas de suministros (bebida, medicinas, fuego y munición).
Con nuestro lore: EVO vende la natilla como recuerdo de la isla; Evo en un elfo lo vuelve rápido y silencioso; la
tormenta huele a Typhon (hilo abierto). Sigue a la zona militar: el transporte de los Militares cae en la costa.
0-41 igual que v26b (base, campo, epílogo). Tauren a la derecha (página par), Cairne a la izquierda, máx. 170.
Uso: guion_v26g.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v26g.json)
"""
import importlib.util
import json
import sys
from pathlib import Path

_e = importlib.util.spec_from_file_location('guion_v26b', Path(__file__).resolve().parent.parent / 'dialogo_v26b' / 'guion_v26b.py')
v26b = importlib.util.module_from_spec(_e)
_e.loader.exec_module(v26b)

CARIBE = [
    ('right', '¿Anciano? ¿Seguimos vivos? Ese transporte de los Militares bajó más rápido que mi cena de anoche. ¿Dónde hemos caído?'),
    ('left', 'En la Costa del Caribe, isla de Eurica. Nos derribaron desde la orilla. Decían que eran bárbaros... pero mira esos ojos verdes.'),
    ('right', '¿Elfos de la noche? Si los elfos sólo comen bayas y hojitas. Como yo, que sólo como hierba.'),
    ('left', 'Eso dijiste del pastel de la feria. Esta isla vive de turistas: cinco monumentos, del faro de Gálata al Coliseo del Titán.'),
    ('right', 'Déjame adivinar: un dulce típico de la isla, receta secreta, con tres letras en el envoltorio.'),
    ('left', 'E-V-O, en cada caja del puerto. Lo vendían como recuerdo. Los elfos lo probaron en sus fiestas de luna, y Evo los hizo rápidos y silenciosos.'),
    ('right', '¿Elfos que no se oyen venir? Genial. ¿Y ese cielo raro sobre el mar? ¿Va a llover natilla?'),
    ('left', 'Tormentas de radiación: el clima de esta isla nunca fue normal. Pero estas huelen a Typhon, el gemelo de la tormenta. Alguien las llama.'),
    ('right', '¿Una tormenta con motosierra? Prefiero el granizo: al menos se puede chupar.'),
    ('left', 'Aquí no se chupa nada. Los supervivientes dejaron cajas: bebida, medicinas, fuego y munición. El oro de las muestras las abre.'),
    ('right', '¿Cajas de bebida? Ahora sí me gusta el Caribe. ¿Y el transporte? ¿Volvemos nadando?'),
    ('left', 'Se repara, pero no con elfos encima. Vienen por tandas y sus jefes lanzan a los suyos desde los acantilados. Cada caído suelta su muestra.'),
    ('right', 'Pues a vaciarles la barriga, mi especialidad. Y luego, un baño en la playa.'),
    ('left', 'Primero la playa limpia; luego el baño, y nada de lavarte los cuernos en el mar. ¡Adelante!'),
]
GUIONES = v26b.GUIONES + [CARIBE]
assert all(len(g) == 14 for g in GUIONES)
assert all(len(t) <= 170 for g in GUIONES for _, t in g), max((len(t), t) for g in GUIONES for _, t in g)
assert all([s for s, _ in g] == ['right', 'left'] * 7 for g in GUIONES)

if __name__ == '__main__':
    R = sys.argv[1]
    d = json.load(open(R + '/orig.json'))
    d['name'] = 'Zona militar, epílogo y Costa del Caribe (v26g)'
    d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
    d['portraits']['right'].update(model='tauren', name='TAUREN')
    L = [m for g in GUIONES for m in g]
    d['messages'] = [{'id': f'message-{i + 1}', 'speaker': s, 'text': t, 'presentation': 'wide'}
                     for i, (s, t) in enumerate(L)]
    json.dump(d, open(R + '/v26g.json', 'w'), ensure_ascii=False, indent=1)
    print(len(L), 'mensajes; Caribe', max(len(t) for _, t in CARIBE), 'caracteres como máximo')
