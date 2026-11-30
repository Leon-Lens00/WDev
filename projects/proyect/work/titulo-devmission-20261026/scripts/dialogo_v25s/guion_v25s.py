#!/usr/bin/env python3
"""v25s (26/11/2026): guion de llegada con Village Protectors (cuarto escenario, 14 mensajes más: 42-55).

Los de Swamped Temple, la Ciudadela y Gold Port siguen igual (dialogo_v24j/guion_v24j.py). El de VP parte del borrador
que le gustó a Leon y se rehace con el mapa nuevo: "al empezar la wave apareceremos en la izquierda ... al tomar el
cofre ... apareceremos en el tramo derecho ... y apareceremos en el centro"; "para cambiar de tramos sera obligatorio
eliminar a todos los enemigos"; el Pozo del Sol "haciendo de efecto especial su animacion morada ... al terminar las
tandas tomara su color amarillo". Sin las torres de la muerte (el escenario no las tiene).
Uso: guion_v25s.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v25s.json, con 'paladin' para el validador).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'dialogo_v24j'))
from guion_v24j import GUIONES as ANTES

ALDEA = [
    ('right', 'Anciano, ¿qué hacemos en una aldea que no sale en ningún mapa? Casi me pierdo tres veces buscando la entrada.'),
    ('left', 'Por eso sigue en pie, joven. En su centro está el Pozo del Sol, cuya luz cura a quien lo protege. Pero míralo desde aquí: brilla morado.'),
    ('right', '¿Morado? Eso no es luz de sol. Eso es natilla tubby con mala digestión.'),
    ('left', 'Casi. La grieta por la que cruzó la natilla no se cerró: ahora salen demonios, y su magia oscura está pudriendo el pozo.'),
    ('right', '¿Demonios? Con lo que me costó acostumbrarme a los nagas bailarines.'),
    ('left', 'Los manda Vulcanus, un señor del fuego que quiere la magia del pozo para él. Sin ella no habrá cura para nadie.'),
    ('right', 'Pues vamos directos al pozo. ¿Qué hacemos en la otra punta de la aldea?'),
    ('left', 'La aldea está partida en tres y los demonios entran por aquí, el oeste. Primero limpiamos esta zona; luego el este, y al final el centro.'),
    ('right', '¿Y si dejo alguno vivo para después? Por cortesía.'),
    ('left', 'Entonces no cruzamos. Mientras quede un demonio en pie, el camino a la zona siguiente sigue cerrado. Sin jefe y sin nadie vivo, pasamos.'),
    ('right', 'Zombis, banshees, esqueletos... ¿y al final de cada tanda, uno de sus jefes?'),
    ('left', 'Y al final, Vulcanus en persona con sus demonios de lava, junto al pozo. Si cae, el pozo volverá a brillar dorado.'),
    ('right', 'Entendido: limpiar, cruzar y que nadie toque el pozo. Y no beber de él sin permiso.'),
    ('left', 'Y nada de lavarte los cuernos en él. ¡Adelante!'),
]
GUIONES = ANTES + [ALDEA]
assert len(GUIONES) == 4 and all(len(g) == 14 for g in GUIONES)
assert all(len(t) <= 170 for g in GUIONES for _, t in g), max(len(t) for g in GUIONES for _, t in g)
assert [s for s, _ in ALDEA] == ['right', 'left'] * 7

if __name__ == '__main__':
    R = sys.argv[1]
    d = json.load(open(R + '/orig.json'))
    d['name'] = 'Llegada por escenario (v25s)'
    d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
    d['portraits']['right'].update(model='tauren', name='TAUREN')
    L = [m for g in GUIONES for m in g]
    d['messages'] = [{'id': f'message-{i + 1}', 'speaker': s, 'text': t, 'presentation': 'wide'}
                     for i, (s, t) in enumerate(L)]
    json.dump(d, open(R + '/v25s.json', 'w'), ensure_ascii=False, indent=1)
    print(len(L), 'mensajes')
