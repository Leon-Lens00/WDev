#!/usr/bin/env python3
"""v31i (04/12/2026): guion v30g con la Ciudadela al día (el gigante de la montaña es ahora el zombi Peruano).
Base: v30g (03/12/2026), diálogos de llegada con todos los personajes.

Leon: "un rework a los dialogos iniciales de cada mapa introduciendo participacion de los demas personajes y no solo
cairne y tauren ... en el mapa 1 podrian hablar ciertos personajes solo un poco y otros mas ... en el mapa militar,
el militar podria tener la palabra ya que es militar y conoce la zona".
Misma historia que v26m/v26n (natilla, Evo, EVO, el templo de Zandalar, Typhon), repartida entre los 9 personajes.
Protagonista por mapa: pantano Cairne y Tauren; ciudadela Soldado e Invoker; Gold Port Soldado; aldea Fénix; Caribe
Soldado e Yetix; base militar Soldado; campo Yetix; selva Lob; templo Ivan; epílogo todos.
Celdas: 0 Tauren, 1 Cairne, 2 Ivan, 3 Fénix, 4 Invoker, 5 Soldado, 6 Lob, 7 Yetix, 8 Shinigami.
Lados: Cairne siempre a la izquierda y Tauren a la derecha; los demás, en su primera frase de la conversación, al lado
contrario del que acaba de hablar, y allí se quedan. Los bloques sin uso (epílogos viejos) quedan cortos.
Uso: guion_v31i.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v30g-{1,2,3}.json y RAIZ/v30g-paginas.json)
"""
import json
import sys

TA, CA, IV, FX, IN, SO, LO, YE, SH = range(9)
NOMBRE = ['TAUREN', 'CAIRNE', 'IVAN', 'FÉNIX', 'INVOKER', 'SOLDADO', 'LOB', 'YETIX', 'SHINIGAMI']

PANTANO = [
    (TA, 'Anciano Cairne, este pantano huele peor que de costumbre. Y eso que ya olía a pescado de la semana pasada.'),
    (CA, 'Huele a natilla, joven. Natilla tubby, de un mundo lejano llamado Tubbyland. Una grieta la ha escupido aquí, barril a barril.'),
    (LO, "Natilla o no, aquí huele a presa. Mur'guls, nagas... y algo dulce que les corre por la sangre."),
    (CA, 'Esa cosa dulce es Evo. No sólo enferma: aprende. Cada bocado vuelve a los nagas más listos y más fuertes.'),
    (TA, '¿Una natilla que aprende? Yo llevo años entrenando y sigo sin aprender a cocinar.'),
    (IV, 'Por eso Cairne nos llamó a todos. Ningún guerrero solo puede con algo que se adapta a cada golpe.'),
    (YE, '¿A todos? Yo vine porque me prometieron frío. Esto es una sopa caliente con mosquitos.'),
    (CA, 'Verás nagas que cambian en plena batalla: uno cualquiera, luego un élite y al final un jefe. Evo los va subiendo de rango.'),
    (TA, '¿Y hay cura?'),
    (CA, 'Con muestras de natilla infectada se hace la cura. Y los espíritus me muestran un templo troll en Zandalar, donde late lo que alimenta la grieta.'),
    (LO, 'Muestras, templo... Yo sólo oí «cazar». Que salgan de tres en tres, que yo los cuento.'),
    (CA, 'Vendrán en tandas, y cada jefe llamará a los suyos y los lanzará hacia nosotros. Que no os toquen: un arañazo basta.'),
    (TA, 'Tranquilo, anciano. Yo sólo como hierba.'),
    (CA, 'Eso dijiste del pastel de la última feria. ¡Adelante!'),
]
CIUDADELA = [
    (TA, 'Anciano, otra vez los peruanos. Están en la plaza, saludando y pidiendo entrar en el grupo.'),
    (CA, 'Esta vez es distinto. Mírales los ojos: blancos como la natilla. Evo ha llegado a la ciudadela.'),
    (IN, '¿Peruanos? Esperaba un rival digno de mis esferas, no una fiesta de barrio.'),
    (SO, 'No te confíes, mago. Patrullan en grupo y cubren las esquinas. Evo los organiza como a una milicia.'),
    (CA, 'Alguien montó un puesto en el mercado: «Postre importado, receta secreta». Eran los barriles de la grieta.'),
    (TA, 'Y harían cola desde el amanecer. Una cola de horas por un postre gratis... Eso sí me lo creo.'),
    (SO, 'Lo raro es quién lo atendía: gente con un emblema de tres letras, E-V-O. En Tubbyland, los Militares llevamos años contra ellos.'),
    (CA, 'Los Evolucionistas. Tomaron la vieja fábrica de natilla de Tubbyland para convertirla en armas.'),
    (TA, '¿Armas de natilla? ¿Qué disparan, flanes?'),
    (SH, 'Disparan a sus propios vecinos. Las almas de esta ciudadela ya hacen cola... pero no para el postre.'),
    (TA, 'Antes también querían entrar al grupo. ¿Cómo sé que ahora es el virus?'),
    (CA, 'Porque antes traían comida. Ahora vienen a por ti. Y hasta el Peruano de siempre camina sin pulso: Evo ya no distingue vivos de muertos.'),
    (IN, 'Vivo o muerto, un meteorito los iguala a todos. Que empiece la función.'),
    (CA, 'Primero la cura, luego el grupo. ¡Que los ancestros nos guíen hasta ese templo!'),
]
PUERTO = [
    (TA, 'Gold Port, anciano. Barcos, oro, mercaderes... y nadie regateando. Mala señal.'),
    (SO, 'Peor que mala. Esos rasos y fusileros forman como una guarnición de verdad. Alguien los entrenó, y con natilla de por medio.'),
    (CA, 'Los mercaderes compraron un cargamento de «crema de Tubbyland» a un capitán sin nombre. La vendieron como postre de reyes.'),
    (TA, 'Déjame adivinar: el capitán llevaba un emblema de tres letras.'),
    (SO, 'E-V-O, bordado en la vela. Es su táctica: prueban la natilla en cada pueblo para ver en quién evoluciona mejor.'),
    (IV, 'Y en los humanos crece deprisa. Las hechiceras ya lanzan hechizos que no aprendieron en ninguna academia.'),
    (TA, '¿Y los motores de asedio? No me digas que el motor también comió natilla.'),
    (SO, 'El motor no, pero el que lo conduce sí. Y el grifo de arriba es apoyo aéreo. Os marco los objetivos: primero los que disparan.'),
    (FX, 'Del cielo me encargo yo. Ningún grifo vuela más alto que el fuego.'),
    (CA, 'Cuanto más dura la batalla, más grandes salen sus jefes: Evo aprende de cada caído.'),
    (TA, 'Dicen que en Tubbyland todo empezó con una aspiradora, Noo-Noo. ¿También ha cruzado?'),
    (SO, 'Todavía no. Y si la ves, no la enchufes. Es una orden.'),
    (CA, 'El oro es para armas y mejoras. Cada humano deja su muestra, y la ruta del capitán acaba donde mis visiones: en Zandalar.'),
    (SO, 'Entonces, en marcha. ¡Formación y adelante!'),
]
ALDEA = [
    (TA, 'Anciano, ¿qué hacemos en una aldea que no sale en ningún mapa? Casi me pierdo tres veces buscando la entrada.'),
    (CA, 'Por eso sigue en pie, joven. En su centro está el Pozo del Sol, cuya luz cura a quien lo protege.'),
    (FX, 'Pero mirad su luz: brilla morada. Yo nací de un fuego como ése, y ahora está enfermo. Lo siento arder mal desde aquí.'),
    (TA, '¿Morado? Eso no es luz de sol. Eso es natilla tubby con mala digestión.'),
    (FX, 'Casi. La grieta no se cerró: ahora salen demonios, y Evo se les ha metido dentro. Su magia oscura está pudriendo el pozo.'),
    (SH, 'Demonios... Sus almas no van a ningún sitio, vuelven al vacío. Al menos no dejan papeleo.'),
    (CA, 'Los manda Vulcanus, un señor del fuego. Quiere la magia del pozo para que Evo evolucione más deprisa. Sin el pozo no habrá cura.'),
    (IN, '¿Un señor del fuego? Que traiga su lava. Yo traeré un sol entero.'),
    (FX, 'La aldea está partida en tres y los demonios entran por el oeste. Primero esta zona, luego el este y al final el centro.'),
    (TA, '¿Y si dejo alguno vivo para después? Por cortesía.'),
    (CA, 'Entonces no cruzamos. Mientras quede un demonio en pie, el camino a la zona siguiente sigue cerrado.'),
    (SH, 'Ya me encargo de que no quede ninguno. Es mi especialidad.'),
    (FX, 'Si Vulcanus cae, el pozo brillará dorado y su luz señalará el camino al templo. Yo lo encenderé de nuevo.'),
    (CA, 'Y nada de lavarte los cuernos en él, joven. ¡Adelante!'),
]
BASE = [
    (TA, '¿Y esto? Muros, torres, polvorines, tanques... Parece el patio de juegos de un general con demasiado presupuesto.'),
    (SO, 'Es mi base. Los Militares la levantamos tras cruzar la grieta para cazar a EVO desde Azeroth. El transporte reparado nos trajo aquí.'),
    (CA, 'Demasiado silencio para un cuartel, soldado.'),
    (SO, 'Lo sé. Ni un centinela en la torre ni una voz en la radio. Algo pasó en el comedor: EVO coló raciones de natilla.'),
    (SH, 'Ahí vienen tus compañeros, arrastrando los pies. Sus almas ya se fueron; lo que queda es un títere.'),
    (TA, '¿Soldados zombis? Al menos ya no piden que les saluden.'),
    (SO, 'No lo hagáis por mí: hacedlo por ellos. Necrófagos, abominaciones, gárgolas... Conozco cada pasillo de esta base.'),
    (YE, '¿Y el campo de fuera? Desde la muralla se oye algo... ¿graznar? Ese sonido lo conozco.'),
    (SO, 'Viene por el oeste y viene a por esta base. Primero la limpiamos; luego salimos a recibirlo.'),
    (CA, 'Estos soldados rodean y flanquean, y sus jefes lanzan a los suyos por encima de los muros. Cada caído deja su muestra.'),
    (TA, 'Muestras de natilla militar. Seguro que sabe a ración de campaña.'),
    (SH, 'Dejadme a los que no quieren irse. Una banshee es sólo un alma con mala educación.'),
    (SO, 'Sector por sector: yo marco, vosotros limpiáis. Cuando acabemos, los tanques vuelven a ser nuestros.'),
    (CA, 'Y nada de probar esa ración, joven. ¡A formar! ¡Adelante!'),
]
CAMPO = [
    (TA, '¡Pingüinos! Cientos de pingüinos con casco, hachas y cohetes cruzando el campo. ¿Desde cuándo los pingüinos van a la guerra?'),
    (YE, 'Desde que probaron la natilla. Vienen de la Base Helada, mi casa. Eran mis vecinos... y ahora marchan como un ejército.'),
    (SO, 'Un puesto de Tubbyland en la nieve. EVO les vendió su receta para el frío. Van armados hasta el pico.'),
    (TA, '¿Y por qué guiñan el ojo y tiran besos a todo lo que se mueve? Hasta a mí me silbaron.'),
    (YE, 'Evo se les subió a la cabeza: coquetean con su presa antes de picotearla. Aunque siempre fueron un poco así.'),
    (CA, '¿Y quién los manda, Yetix? Marchan con demasiado orden.'),
    (YE, 'Ése es el problema, anciano. Los mando... yo. O algo con mi cara: EVO hizo una copia mía con natilla.'),
    (LO, '¿Dos Yetix? Uno ya ocupa medio campo. Dime a cuál muerdo cuando lleguemos.'),
    (YE, 'Al feo. Le prometieron que la natilla haría eternos a mis pingüinos y que el calor nunca los derretiría. Mintieron.'),
    (SO, 'Y ahora quiere los tanques de mi base para cruzar la grieta con su ejército. Eso no va a pasar.'),
    (TA, 'Pingüinos en tanques... Eso ya no es una guerra, es un desfile.'),
    (FX, 'Un desfile sobre hielo. Mi fuego lo deshará, Yetix... si me das permiso.'),
    (YE, 'Derrite lo que haga falta. Ya lo volveré a congelar cuando salvemos el mundo.'),
    (CA, 'Y nada de adoptar un pingüino de mascota. Con los tanques llegaremos a Zandalar. ¡Adelante!'),
]
CARIBE = [
    (TA, '¿Anciano? ¿Seguimos vivos? El barco que tomamos tras la aldea se hundió más rápido que mi cena de anoche.'),
    (CA, 'Estamos en la Costa del Caribe, isla de Eurica. La luz del pozo dorado señalaba aquí. Nos hundieron desde la orilla.'),
    (YE, '¡Arena, sol y treinta grados! Me estoy derritiendo. ¿Quién eligió este destino?'),
    (IV, 'El pozo, Yetix. Y mira esos ojos verdes entre los árboles: elfos de la noche, primos lejanos de mi pueblo.'),
    (TA, '¿Elfos? Si los elfos sólo comen bayas y hojitas. Como yo, que sólo como hierba.'),
    (CA, 'Eso dijiste del pastel de la feria. Esta isla vive de turistas y de un dulce típico con tres letras en el envoltorio.'),
    (IN, 'E-V-O, otra vez. Los elfos lo probaron en sus fiestas de luna, y Evo los hizo rápidos y silenciosos.'),
    (SO, '¡Eh! Ese trasto que humea en la playa es un transporte de los Militares. Mi gente cruzó la grieta persiguiendo a EVO.'),
    (TA, 'Entonces son de los nuestros. ¿Y ese cielo raro sobre el mar? ¿Va a llover natilla?'),
    (SO, 'Tormentas de radiación. Pero éstas huelen a Typhon, el gemelo de la tormenta. Alguien las está llamando.'),
    (YE, '¿Una tormenta? Por fin algo fresco. ¿Trae granizo?'),
    (SO, 'Trae problemas. El transporte llevaba bebida, medicinas, fuego y munición... y un mapa con Zandalar en rojo.'),
    (IN, 'Entonces el plan es sencillo: los elfos caen, el transporte vuela y yo me llevo el mérito.'),
    (CA, 'Vienen por tandas y sus jefes lanzan a los suyos desde los acantilados. ¡Adelante!'),
]
SELVA = [
    (LO, '¡Por fin, Zandalar! Huelo raptores, orcos y tambores. Esta selva es un coto de caza.'),
    (TA, 'Y mariposas del tamaño de mi cabeza. ¿Se comen?'),
    (CA, 'Ni lo pienses. Al fondo de esta selva está el templo de mis visiones. Desde allí late el poder que mantiene abierta la grieta.'),
    (LO, 'Primero hay que llegar. Esos tambores son de orcos de la Horda, acampados para proteger a los Zandalari.'),
    (CA, 'Y no vienen solos: arrean dinosaurios con sus tambores. Evo los vuelve sordos al dolor, a orcos y a bestias.'),
    (LO, 'Un raptor infectado no se cansa nunca. Lo sé porque yo tampoco. No dejéis que os rodeen.'),
    (TA, '¿Y qué hay en ese templo? ¿Un tesoro troll? ¿Un banquete?'),
    (SH, 'Un altar de los loa, los dioses troll. Huele a almas viejas. EVO lo usa para alimentar a Evo con su poder.'),
    (CA, 'Si lo logra, Evo dejará de ser un virus: será un dios.'),
    (TA, '¿Un dios de natilla? Ése sí me lo como entero... con permiso de los loa.'),
    (IN, 'Ni con permiso. A los dioses no se les come: se les supera. Y yo tengo práctica.'),
    (LO, 'El rey de esta selva es un tiranosaurio. Evo probó su sangre y ahora obedece al tambor. Ése es mío.'),
    (TA, '¿Un tiranosaurio? Dime que es herbívoro. Como yo.'),
    (CA, 'Eso dijiste del pastel de la feria. ¡Por los ancestros, adelante!'),
]
TEMPLO = [
    (TA, 'El templo. Escaleras, estatuas, serpientes de piedra... y un zumbido que me revuelve el estómago. Y no es hambre.'),
    (CA, 'Es el poder del altar. EVO ya empezó el ritual: la grieta se abre más con cada latido.'),
    (IV, 'Y en la entrada... elfos de sangre. Mi pueblo. Hambrientos de magia, como siempre temí.'),
    (TA, '¿Son guías turísticos?'),
    (IV, 'Ojalá. EVO les prometió el altar, y los Zandalari les prestaron sus bestias: raptores y saurios del templo.'),
    (FX, 'Huelo la llama de un fénix ahí dentro. Uno de los tuyos la lleva, Ivan.'),
    (IV, "Kael'thas, mi príncipe. Si Evo lo tiene, ya no es quien era. Me toca a mí devolverle la luz."),
    (IN, 'Sus magos de sangre roban hechizos ajenos. Que intenten robar los míos: se les quemarán las manos.'),
    (CA, 'Un sacerdote de EVO dirige el ritual junto al altar. Mientras quede uno de los suyos en pie, el ritual sigue.'),
    (TA, 'Entonces cada elfo que cae es un latido menos. Me gusta esta cuenta.'),
    (IV, 'Y cada muestra servirá para la cura. Este templo guarda el origen de Evo y la forma de pararlo.'),
    (CA, 'Lo guarda un espinosaurio, y las bestias cargan escaleras abajo. Lejos del borde y cerca de mí.'),
    (FX, 'Si alguien cae, yo lo levanto. Para eso renazco.'),
    (IV, 'Por mi pueblo y por todos los que cayeron desde el pantano. ¡Adelante!'),
]
EPILOGO = [
    (TA, '¡El altar se apagó! Se acabó el zumbido. ¿Ganamos? ¿Ya puedo volver a comer postre?'),
    (CA, 'Detuvimos el ritual, joven. Mirad las muestras: nagas, peruanos, humanos, demonios, elfos, muertos, pingüinos, orcos y dinosaurios.'),
    (IV, "Kael'thas descansa. Y mi pueblo, por fin, puede volver a mirar al sol."),
    (YE, 'Y mis pingüinos ya no coquetean con nadie. Bueno... casi nadie.'),
    (CA, 'Pero el altar no creaba el poder: lo recibía. Algo al otro lado de la grieta lo alimentaba, y al cortarlo... ha notado que existimos.'),
    (SH, 'Lo sentí al segar al sacerdote. Antes de irse, su alma gritó un nombre: Typhon, el gemelo de la tormenta.'),
    (SO, 'El de las tormentas del Caribe. Y donde va Typhon va Pazuzu. EVO sólo era su mensajero.'),
    (TA, 'O sea, que tumbamos la tienda... y la tienda era una sucursal.'),
    (IN, 'Una sucursal muy bien surtida. Admito que fue una gira entretenida.'),
    (LO, 'Y la próxima cacería será al otro lado de la grieta. No pienso perdérmela.'),
    (FX, 'Azeroth era su campo de pruebas. Con estas muestras haremos la primera cura, pero no basta.'),
    (SO, 'Hay que cruzar la grieta y llegar a la vieja fábrica de natilla. Los Militares pondremos los tanques.'),
    (CA, 'Esto no ha sido el final, amigos: apenas es el comienzo.'),
    (TA, 'Entonces me llevo provisiones. Hoy Azeroth respira; mañana, Tubbyland.'),
]
SIN_USO = [(TA if i % 2 == 0 else CA, '...') for i in range(14)]

# Bloques de 14 páginas en cada juego (rangos de Dlg_Abrir): 1 = Esc 0 1 2 3 y sin uso; 2 = Esc 4 5, sin uso y Esc 6;
# 3 = Esc 7 8 y epílogo final.
JUEGOS = {1: [PANTANO, CIUDADELA, PUERTO, ALDEA, SIN_USO],
          2: [BASE, CAMPO, SIN_USO, CARIBE],
          3: [SELVA, TEMPLO, EPILOGO]}
for gs in JUEGOS.values():
    assert all(len(g) == 14 for g in gs)
    assert all(len(t) <= 170 for g in gs for _, t in g), max((len(t), t) for g in gs for _, t in g)

# Rotación de las 3 voces de cada personaje (Hero_NewVoice celda*3 + k).
VOZ = ['Units\\Orc\\Tauren\\TaurenWhat1.wav', 'Units\\Orc\\Tauren\\TaurenReady1.wav', 'Units\\Orc\\Tauren\\TaurenYes3.wav',
       'Units\\Orc\\Cairne\\CairneWhat3.wav', 'Units\\Orc\\Cairne\\CairnePissed4.wav', 'Units\\Orc\\Cairne\\CairneYes1.wav',
       'Units\\Human\\Kael\\KaelWhat1.wav', 'Units\\Human\\Kael\\KaelReady1.wav', 'Units\\Human\\Kael\\KaelYes1.wav',
       'Units\\Human\\Phoenix\\PhoenixWhat1.wav', 'Units\\Human\\Phoenix\\PhoenixYes3.wav', 'Units\\Human\\Phoenix\\PhoenixYes1.wav',
       'Units\\Human\\Kael\\KaelWhat3.wav', 'Units\\Human\\Kael\\KaelYesAttack1.wav', 'Units\\Human\\Kael\\KaelYes3.wav',
       'Units\\Human\\TheCaptain\\CaptainWhat3.wav', 'Units\\Human\\TheCaptain\\CaptainWarcry1.wav', 'Units\\Human\\TheCaptain\\CaptainYes2.wav',
       'war3mapImported\\LobSlec.mp3', 'war3mapImported\\LobUp01.mp3', 'war3mapImported\\LobUp02.mp3',
       'war3mapImported\\YetixUp01.mp3', 'war3mapImported\\Yetix02Up.mp3', 'war3mapImported\\YetixGemi.mp3',
       'Units\\Undead\\Banshee\\BansheeWhat1.wav', 'Units\\Undead\\Banshee\\BansheeYes2.wav', 'Units\\Undead\\Banshee\\BansheeYesAttack1.wav']


def paginas(g):
    """Por página: (celda que habla, lado izquierdo?, retrato izquierdo, retrato derecho, voz)."""
    lado = {CA: 'left', TA: 'right'}
    prev = None
    for c, _ in g:
        if c not in lado:
            lado[c] = 'right' if prev is None or lado[prev] == 'left' else 'left'
        prev = c
    out, vistos, nvoz = [], set(), {}
    for i, (c, _) in enumerate(g):
        izq = next((x for x, _ in g[i::-1] if lado[x] == 'left'), None)
        if izq is None:
            izq = next((x for x, _ in g[i:] if lado[x] == 'left'), CA)
        der = next((x for x, _ in g[i::-1] if lado[x] == 'right'), None)
        if der is None:
            der = next((x for x, _ in g[i:] if lado[x] == 'right'), TA)
        voz = ''
        if g is not SIN_USO and (c not in vistos or i == 13):
            k = nvoz.get(c, 0)
            nvoz[c] = k + 1
            voz = VOZ[c * 3 + k % 3]
        vistos.add(c)
        out.append((c, lado[c], izq, der, voz))
    return out


if __name__ == '__main__':
    R = sys.argv[1]
    meta = {}
    for k, gs in JUEGOS.items():
        d = json.load(open(R + '/orig.json'))
        d['name'] = f'Diálogos de llegada con todos los personajes (v30g, juego {k})'
        d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
        d['portraits']['right'].update(model='tauren', name='TAUREN')
        pg = [p for g in gs for p in paginas(g)]
        L = [m for g in gs for m in g]
        d['messages'] = [{'id': f'message-{i + 1}', 'speaker': pg[i][1], 'text': t, 'presentation': 'wide'}
                         for i, (_, t) in enumerate(L)]
        json.dump(d, open(f'{R}/v30g-{k}.json', 'w'), ensure_ascii=False, indent=1)
        meta[k] = [{'celda': c, 'lado': s, 'izq': a, 'der': b, 'voz': v, 'nombre': NOMBRE[c]} for c, s, a, b, v in pg]
        print(k, len(L), 'mensajes; el más largo', max(len(t) for _, t in L))
    json.dump(meta, open(f'{R}/v30g-paginas.json', 'w'), ensure_ascii=False, indent=1)
