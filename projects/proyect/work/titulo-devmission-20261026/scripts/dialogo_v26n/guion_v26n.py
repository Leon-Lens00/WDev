#!/usr/bin/env python3
"""v26n (27/11/2026): tercer juego de diálogo con la dupla de cada escenario Zandalari.

Leon: "en la jungla tambien saldran dino ... asi que sera orcos con dinos y sanguinarios con dino, dupla, tambien se
indicara eso en el lore o dialogo de los personajes".
Sobre guion_v26m: la selva habla de orcos que arrean dinosaurios (raptores, tricerátops y el tiranosaurio que avisaba
"algo grande"); el templo, de elfos de sangre con las bestias de los Zandalari (raptores, ceratosaurio, espinosaurio);
el epílogo suma los dinosaurios a las muestras. Primer y segundo juego, sin cambios (los de v26m).
Uso: guion_v26n.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v26n-3.json)
"""
import importlib.util
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parent.parent
e = importlib.util.spec_from_file_location('guion_v26m', D / 'dialogo_v26m' / 'guion_v26m.py')
v26m = importlib.util.module_from_spec(e)
e.loader.exec_module(v26m)

SELVA = list(v26m.SELVA)
SELVA[3] = ('left', 'Son orcos de la Horda, acampados para proteger a los Zandalari. Y no vienen solos: arrean dinosaurios de la selva con sus tambores.')
SELVA[5] = ('left', 'Evo los vuelve sordos al dolor, a orcos y a bestias. Un raptor infectado no se cansa nunca. No dejes que te rodeen.')
SELVA[9] = ('left', 'Ni con permiso. Primero, la selva: orcos y dinosaurios cierran el camino. Cuando caigan sus jefes, el sendero al templo quedará libre.')
SELVA[10] = ('right', 'Orcos, raptores, tricerátops con cuernos... ¿Algo más que deba saber?')
SELVA[11] = ('left', 'Que el rey de esta selva es un tiranosaurio. Evo probó su sangre y ahora obedece al tambor de los orcos. Hace temblar el suelo.')
SELVA[12] = ('right', '¿Un tiranosaurio? Dime que es herbívoro. Como yo.')
TEMPLO = list(v26m.TEMPLO)
TEMPLO[3] = ('left', 'Elfos de sangre, hambrientos de magia. EVO les prometió el altar, y los Zandalari les prestaron sus bestias: raptores y saurios del templo.')
TEMPLO[4] = ('right', '¿Elfos hambrientos con lagartos gigantes? Por fin alguien que me entiende... y alguien que me quiere comer.')
TEMPLO[11] = ('left', 'Primero el altar. Lo guarda un espinosaurio, y las bestias cargan escaleras abajo. Mantente lejos del borde y cerca de mí.')
EPILOGO = list(v26m.EPILOGO)
EPILOGO[1] = ('left', 'Detuvimos el ritual, joven. Mira las muestras: nagas, peruanos, humanos, demonios, elfos, muertos, pingüinos, orcos, elfos de sangre y dinosaurios.')
TRES = [SELVA, TEMPLO, EPILOGO]
assert all(len(g) == 14 for g in TRES)
assert all(len(t) <= 170 for g in TRES for _, t in g), max((len(t), t) for g in TRES for _, t in g)
assert all([s for s, _ in g] == ['right', 'left'] * 7 for g in TRES)

if __name__ == '__main__':
    R = sys.argv[1]
    d = json.load(open(R + '/orig.json'))
    d['name'] = 'Selva y templo Zandalari con dinosaurios y epílogo del comienzo (v26n, tercer juego)'
    d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
    d['portraits']['right'].update(model='tauren', name='TAUREN')
    L = [m for g in TRES for m in g]
    d['messages'] = [{'id': f'message-{i + 1}', 'speaker': s, 'text': t, 'presentation': 'wide'}
                     for i, (s, t) in enumerate(L)]
    json.dump(d, open(f'{R}/v26n-3.json', 'w'), ensure_ascii=False, indent=1)
    print(3, len(L), 'mensajes; el más largo', max(len(t) for _, t in L))
