#!/usr/bin/env python3
"""v25x (27/11/2026): diálogos con la infección Evo y un epílogo al dorarse el Pozo del Sol.

Leon: "dale otro dialogo de los personajes, debe ser muy referido a la infeccion, ademas tomando en cuenta el lore de
slendytubbies Devil Among Us cuenta algo de que la infeccion es Evo o algo asi para profundizar todos nuestros dialogos
y sean mejor disfrutables e interesantes junto a su tono bromista".

Lore (perfil en skills/claude/mapa-dev-mission/references/lore-infeccion-evo.md): en The Devil Among Us (fan game de
PixelCore) EVO Control tiene la vieja fábrica de natilla y fabrica armas; aquí EVO (los Evolucionistas) prueba la
natilla por los pueblos de Azeroth a través de la grieta, y la infección "Evo" aprende y sube de rango (común, élite,
jefe), como la Mutación Evo del mapa.
Los cuatro de llegada siguen con 14 mensajes (0-55, Dlg_Abrir por escenario) y alternando Tauren (derecha, par) y
Cairne (izquierda, impar), para que las voces por página sigan cuadrando; el epílogo son las páginas 56-69.
Uso: guion_v25x.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v25x.json, con 'paladin' para el validador).
"""
import json
import sys

PANTANO = [
    ('right', 'Anciano Cairne, este pantano huele peor que de costumbre. Y eso que ya olía a pescado de la semana pasada.'),
    ('left', 'Huele a natilla, joven. Natilla tubby, de un mundo lejano llamado Tubbyland. Una grieta la ha escupido aquí, barril a barril.'),
    ('right', '¿Natilla? ¿El postre? Qué miedo... ¿Nos van a matar de un empacho?'),
    ('left', 'Allí la comieron cuatro criaturas de colores, y Tinky Winky acabó cazando a su propia familia. Diez años después, Tubbyland sigue en ruinas.'),
    ('right', 'Ahora entiendo por qué los nagas se mueven así. Pensé que estaban bailando.'),
    ('left', 'Esta natilla es peor que aquella. Los espíritus la llaman Evo: no sólo enferma, aprende. Cada bocado la hace más lista y más fuerte.'),
    ('right', '¿Una natilla que aprende? Yo llevo años entrenando y sigo sin aprender a cocinar.'),
    ('left', 'Por eso verás nagas que cambian en plena batalla: primero uno cualquiera, luego un élite y al final un jefe. Evo los va subiendo de rango.'),
    ('right', '¿Y hay cura?'),
    ('left', 'Los supervivientes de Tubbyland reúnen muestras de natilla infectada para hacerla. Nosotros igual: cada naga que caiga suelta la suya.'),
    ('right', 'O sea, que hay que vaciarles la barriga. Mi especialidad.'),
    ('left', 'Vendrán en tandas, y cada jefe llamará a los suyos y los lanzará hacia nosotros. Que no te toquen: un arañazo basta.'),
    ('right', 'Tranquilo, anciano. Yo sólo como hierba.'),
    ('left', 'Eso dijiste del pastel de la última feria. ¡Adelante!'),
]
CIUDADELA = [
    ('right', 'Anciano, otra vez los peruanos. Están en la plaza, saludando y pidiendo entrar en el grupo.'),
    ('left', 'Esta vez es distinto. Mírales los ojos: blancos como la natilla. Evo ha llegado a la ciudadela.'),
    ('right', '¿Natilla? Si ellos sólo comen arroz con pollo y ceviche.'),
    ('left', 'Alguien montó un puesto en el mercado: «Postre importado, receta secreta». Eran los barriles de la grieta. Hicieron cola desde el amanecer.'),
    ('right', 'Una cola de horas por un postre gratis... Eso sí me lo creo.'),
    ('left', 'Lo raro es quién lo atendía: gente con un emblema de tres letras, E-V-O. Se fueron antes de que nadie probara la primera cucharada.'),
    ('right', '¿Vendedores que no se quedan a cobrar? Eso sí que da miedo.'),
    ('left', 'En Tubbyland hubo un grupo así: los Evolucionistas, EVO. Tomaron la vieja fábrica de natilla para convertirla en armas.'),
    ('right', '¿Armas de natilla? ¿Qué disparan, flanes?'),
    ('left', 'Disparan a sus propios vecinos. Un peruano con Evo ya no quiere entrar al grupo: quiere que el grupo entero acabe en la natilla.'),
    ('right', 'Antes también querían entrar al grupo. ¿Cómo sé que ahora es el virus?'),
    ('left', 'Porque antes traían comida. Ahora vienen a por ti. Y el grandote de la montaña ya era enorme antes de Evo.'),
    ('right', 'Entendido. Primero la cura, luego el grupo. Y nada de aceptar ceviche de desconocidos.'),
    ('left', '¡Que los ancestros nos guíen!'),
]
PUERTO = [
    ('right', 'Gold Port, anciano. Barcos, oro, mercaderes... y nadie regateando. Mala señal.'),
    ('left', 'Los mercaderes compraron un cargamento de «crema de Tubbyland» a un capitán sin nombre. La vendieron como postre de reyes.'),
    ('right', 'Déjame adivinar: el capitán llevaba un emblema de tres letras.'),
    ('left', 'E-V-O, bordado en la vela. EVO no reparte la natilla al azar: la prueba en cada pueblo para ver en quién evoluciona mejor.'),
    ('right', '¿Somos su feria de degustación? Pues el plato se lo devolvemos a golpes.'),
    ('left', 'En los humanos crece deprisa: los caballeros fueron los primeros en repetir. Ni la Luz protege de una segunda ración.'),
    ('right', '¿Y los motores de asedio? No me digas que el motor también comió natilla.'),
    ('left', 'El motor no, pero el que lo conduce sí. Y cuanto más dura la batalla, más grandes y duros salen sus jefes: Evo aprende de cada caído.'),
    ('right', 'Dicen que en Tubbyland todo empezó con una aspiradora, Noo-Noo. ¿También ha cruzado?'),
    ('left', 'Todavía no. Si la ves, no la enchufes.'),
    ('right', 'Anotado. ¿Y qué hacemos con tanto oro?'),
    ('left', 'El oro es para armas y mejoras. Cada humano que caiga deja su muestra; con ellas seguiremos la pista del capitán hasta su origen.'),
    ('right', 'Entonces a trabajar. Y si alguien me ofrece postre...'),
    ('left', '...lo rechazas con los cuernos. ¡Adelante!'),
]
ALDEA = [
    ('right', 'Anciano, ¿qué hacemos en una aldea que no sale en ningún mapa? Casi me pierdo tres veces buscando la entrada.'),
    ('left', 'Por eso sigue en pie, joven. En su centro está el Pozo del Sol, cuya luz cura a quien lo protege. Pero míralo desde aquí: brilla morado.'),
    ('right', '¿Morado? Eso no es luz de sol. Eso es natilla tubby con mala digestión.'),
    ('left', 'Casi. La grieta de la natilla no se cerró: ahora salen demonios, y Evo se les ha metido dentro. Su magia oscura está pudriendo el pozo.'),
    ('right', '¿Demonios con natilla? Con lo que me costó acostumbrarme a los nagas bailarines.'),
    ('left', 'Los manda Vulcanus, un señor del fuego. Quiere la magia del pozo para que Evo evolucione más deprisa. Sin el pozo no habrá cura.'),
    ('right', 'Pues vamos directos al pozo. ¿Qué hacemos en la otra punta de la aldea?'),
    ('left', 'La aldea está partida en tres y los demonios entran por aquí, el oeste. Primero limpiamos esta zona; luego el este, y al final el centro.'),
    ('right', '¿Y si dejo alguno vivo para después? Por cortesía.'),
    ('left', 'Entonces no cruzamos. Mientras quede un demonio en pie, el camino a la zona siguiente sigue cerrado. Sin jefe y sin nadie vivo, pasamos.'),
    ('right', 'Zombis, banshees, esqueletos... ¿y al final de cada tanda, uno de sus jefes?'),
    ('left', 'Y al final, Vulcanus en persona con sus demonios de lava, junto al pozo. Si cae, el pozo volverá a brillar dorado.'),
    ('right', 'Entendido: limpiar, cruzar y que nadie toque el pozo. Y no beber de él sin permiso.'),
    ('left', 'Y nada de lavarte los cuernos en él. ¡Adelante!'),
]
# Epílogo: tras la última tanda de Village Protectors, con el pozo ya dorado (antes de la victoria).
EPILOGO = [
    ('right', '¡El pozo vuelve a brillar dorado! ¿Eso es todo? ¿Ya estamos curados? ¿Puedo volver a comer postre?'),
    ('left', 'Todavía no, joven. Mira las muestras que hemos reunido: nagas, peruanos, humanos, demonios... Evo no es igual en ninguno.'),
    ('right', '¿Una natilla con gustos? A los nagas les sabía a escamas y a los peruanos a ceviche.'),
    ('left', 'Cambia para vivir en cada cuerpo. Por eso salían élites y jefes: cada muerte le enseñaba algo. Es un virus que se entrena con nosotros.'),
    ('right', 'Entonces cada vez que matábamos a uno... ¿le dábamos clases gratis?'),
    ('left', 'Y él a nosotros. La luz del pozo nos deja ver lo que buscaba EVO: una natilla que ninguna cura pueda alcanzar.'),
    ('right', 'Vulcanus también la quería. ¿Trabajaba con ellos?'),
    ('left', 'Era su cliente. EVO vende la natilla a quien pague: capitanes, mercaderes, señores del fuego. La grieta es su ruta de comercio.'),
    ('right', 'O sea, que hemos tumbado al cliente pero no a la tienda.'),
    ('left', 'Exacto. En Tubbyland, EVO aún tiene la vieja fábrica de natilla, y dicen que por allí rondan dos gemelos de la tormenta, Typhon y Pazuzu.'),
    ('right', '¿Gemelos de la tormenta? Ya puestos, que traigan paraguas.'),
    ('left', 'Con estas muestras y la luz del pozo haremos la primera cura. Luego cruzaremos la grieta para cerrarla desde el otro lado.'),
    ('right', 'Vale. Pero si encuentro la aspiradora esa, Noo-Noo, me la quedo. La aldea está hecha un desastre.'),
    ('left', 'Primero la cura y luego la limpieza. Descansa, joven: hoy Azeroth ha ganado.'),
]
GUIONES = [PANTANO, CIUDADELA, PUERTO, ALDEA, EPILOGO]
assert all(len(g) == 14 for g in GUIONES)
assert all(len(t) <= 170 for g in GUIONES for _, t in g), max(len(t) for g in GUIONES for _, t in g)
assert all([s for s, _ in g] == ['right', 'left'] * 7 for g in GUIONES)

if __name__ == '__main__':
    R = sys.argv[1]
    d = json.load(open(R + '/orig.json'))
    d['name'] = 'Llegada por escenario y epílogo Evo (v25x)'
    d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
    d['portraits']['right'].update(model='tauren', name='TAUREN')
    L = [m for g in GUIONES for m in g]
    d['messages'] = [{'id': f'message-{i + 1}', 'speaker': s, 'text': t, 'presentation': 'wide'}
                     for i, (s, t) in enumerate(L)]
    json.dump(d, open(R + '/v25x.json', 'w'), ensure_ascii=False, indent=1)
    print(len(L), 'mensajes')
