import json, copy, sys
R = sys.argv[1]
reg = json.load(open(R + '/evidence/portrait-registry.json'))
c = copy.deepcopy(reg['tauren'])
c.update(name='Cairne', rawcode='dca0', idle=0, talk=1, sourceIdle=0, sourceTalk=1,
         idleVariants=[{'index': 0, 'sourceIndex': 0, 'name': 'Portrait - 2', 'durationMs': 12000, 'sourceName': 'Portrait - 2'}],
         staticIdleVariants=[], file='UI\\Dialogue\\Portraits\\cairne.mdx', preview='assets/dialogue/portraits/cairne.mdx',
         sequenceNames=['Portrait - 2', 'Portrait Talk - 1'])
reg['cairne'] = c
json.dump(reg, open(R + '/evidence/portrait-registry.json', 'w'), ensure_ascii=False, indent=1)
d = json.load(open(R + '/orig.json'))
d['name'] = 'Cairne y el Tauren'
d['portraits']['left'].update(model='cairne', name='CAIRNE', image='reference-x')
d['portraits']['right'].update(model='tauren', name='TAUREN')
L = [
 ('right', 'Anciano Cairne, este lugar está demasiado callado. La gente nos mira desde las ventanas, pero nadie sale a recibirnos.'),
 ('left', 'No son ellos quienes miran, joven. Algo les arrebató el cuerpo. Siento espíritus extraños aferrados a cada uno de ellos.'),
 ('right', '¿Espíritus? Ayer eran gente sencilla, como cualquiera... ¿Qué buscan aquí?'),
 ('left', 'Nos buscan a nosotros. Hablan por sus bocas para pedir un sitio en el grupo. Dirán que vienen en paz y que lucharán a nuestro lado.'),
 ('right', 'Si piden unirse, quizá podríamos escucharlos. Nunca le he negado el fuego a quien llega con hambre.'),
 ('left', 'Esa es la trampa. Quien acepta su compañía les abre la puerta, y el espíritu salta a un cuerpo nuevo. Así cayeron los vecinos, uno tras otro.'),
 ('right', 'Entonces no hay nada que hablar. Ni uno solo entrará en el grupo.'),
 ('left', 'Así es. Cuando los derribes oirás sus voces: gritan, ríen, se burlan. No habla el vecino; habla el espíritu que pierde su refugio.'),
 ('right', '¿Y la gente a la que poseen?'),
 ('left', 'Al derribarlos, el espíritu suelta el cuerpo y vuelve a la tierra. Cada voz que oigas es alguien que recupera su descanso. No titubees.'),
 ('right', 'Vendrán en oleadas, ¿verdad? Cada vez más.'),
 ('left', 'Y al final vendrá el que los guía, el más fuerte de todos. Resiste, toma lo que encuentres y prepárate para él.'),
 ('right', 'Que vengan. Mis cuernos están listos.'),
 ('left', 'Que los ancestros nos guíen. ¡Adelante!'),
]
d['messages'] = [{'id': f'message-{i+1}', 'speaker': s, 'text': t, 'presentation': 'wide'} for i, (s, t) in enumerate(L)]
json.dump(d, open(R + '/v24e.json', 'w'), ensure_ascii=False, indent=1)
