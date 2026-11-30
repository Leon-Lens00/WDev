#!/usr/bin/env python3
"""v24j (25/11/2026): guion de llegada por escenario, sobre el lore de Slendytubbies: The Devil Among Us.

Leon: "modificaremos el lore del inicio, sera ahora algo relacionado con el slendytubbies devil among us, un virus que
llego a warcraft ... agregando como esas peque bromas o humor entre los personajes"; "el mapa de gold sera de
humanos exclusivo, el de ciudadela es de los peruanos y el primero es de los nagas".

Del juego (fan game de PixelCore; wiki de Slendytubbies): diez años después de la Masacre Tubby, los supervivientes de
Tubbyland buscan muestras de natilla infectada para hacer una cura; la infección vino en la natilla (Noo-Noo) y Tinky
Winky fue el primero de los cuatro en sufrirla. Aquí la natilla cruza una grieta a Azeroth.

Los tres diálogos van seguidos en un solo guion (14 mensajes cada uno); v24j.py abre el del escenario elegido
(Dlg_Desde, Dlg_Hasta). Siguen hablando Cairne (izquierda) y el Tauren (derecha), los retratos que ya hay.
Uso: guion_v24j.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v24j.json, con 'paladin' para el validador).
"""
import json
import sys

R = sys.argv[1]

PANTANO = [
    ('right', 'Anciano Cairne, este pantano huele peor que de costumbre. Y eso que ya olía a pescado de la semana pasada.'),
    ('left', 'Huele a natilla, joven. Natilla tubby. Hace años arrasó un mundo lejano, Tubbyland... y ahora una grieta la ha escupido aquí.'),
    ('right', '¿Natilla? ¿El postre? Qué miedo... ¿Nos van a matar de un empacho?'),
    ('left', 'No te rías. Allí la comieron cuatro criaturas de colores, y el primero, Tinky Winky, acabó cazando a su propia familia. El virus va en cada cucharada.'),
    ('right', 'Ahora entiendo por qué los nagas se mueven así. Pensé que estaban bailando.'),
    ('left', 'Encontraron los barriles flotando en el templo y creyeron que era una ofrenda de las mareas. Se la comieron entera, con escamas y todo.'),
    ('right', "¿Hasta los mur'gul? Esos se comen cualquier cosa que no les muerda primero."),
    ('left', 'Fueron los primeros. Ahora todos tienen la mirada vacía y un hambre que no se calma. Si llegan a la costa, Azeroth será otra Tubbyland.'),
    ('right', '¿Y hay cura?'),
    ('left', 'En Tubbyland los supervivientes llevan diez años reuniendo muestras de la natilla infectada para hacerla. Nosotros haremos lo mismo: cada naga que caiga suelta la suya.'),
    ('right', 'O sea, que hay que vaciarles la barriga. Mi especialidad.'),
    ('left', 'Vendrán en oleadas, cada vez más grandes, y al final de cada una saldrán sus jefes. Que no te toquen: un arañazo basta.'),
    ('right', 'Tranquilo, anciano. Yo sólo como hierba.'),
    ('left', 'Eso dijiste del pastel de la última feria. ¡Adelante!'),
]
CIUDADELA = [
    ('right', 'Anciano, otra vez los peruanos. Están en la plaza, saludando y pidiendo entrar en el grupo.'),
    ('left', 'Esta vez es distinto. Mírales los ojos: blancos como la natilla tubby. El virus de Tubbyland ha llegado a la ciudadela.'),
    ('right', '¿Natilla? Si ellos sólo comen arroz con pollo y ceviche.'),
    ('left', 'Alguien montó un puesto en el mercado: «Postre importado, receta secreta». Eran los barriles que cayeron por la grieta. Hicieron cola desde el amanecer.'),
    ('right', 'Una cola de horas por un postre gratis... Eso sí me lo creo.'),
    ('left', 'Ahora el virus habla por ellos. Dicen que quieren unirse al grupo, pero es la natilla buscando bocas nuevas. Un abrazo y estás infectado.'),
    ('right', 'Antes también querían entrar al grupo. ¿Cómo sé que ahora es el virus?'),
    ('left', 'Porque antes traían comida. Ahora vienen a por ti.'),
    ('right', 'Buen argumento. ¿Y el grandote de la montaña? Ese ya era enorme antes de la natilla.'),
    ('left', 'Ahora es enorme y tiene hambre. Los más fuertes saldrán al final de cada oleada para guiar a los demás.'),
    ('right', 'Si los vencemos, ¿vuelven a ser los vecinos de siempre?'),
    ('left', 'Si reunimos bastantes muestras para la cura, sí. Así que ni uno entra al grupo... al menos hasta que se curen.'),
    ('right', 'Entendido. Primero la cura, luego el grupo.'),
    ('left', '¡Que los ancestros nos guíen!'),
]
PUERTO = [
    ('right', 'Gold Port, anciano. Barcos, oro, mercaderes... y nadie regateando. Mala señal.'),
    ('left', 'Los mercaderes compraron un cargamento de «crema de Tubbyland» a un capitán sin nombre. La vendieron como postre de reyes.'),
    ('right', 'Déjame adivinar: era la natilla del virus.'),
    ('left', 'La misma. En Tubbyland, diez años después de la masacre, aún buscan una cura. Aquí bastó un banquete para infectar el puerto entero.'),
    ('right', '¿También los caballeros? Creía que llevaban armadura hasta en la boca.'),
    ('left', 'Fueron los primeros en repetir. Ni la Luz protege de una segunda ración.'),
    ('right', '¿Y los motores de asedio? No me digas que el motor también comió natilla.'),
    ('left', 'El motor no, pero el que lo conduce sí. En este puerto todos son humanos: campesinos, fusileros, hechiceras... y todos tienen la misma hambre.'),
    ('right', 'Dicen que en Tubbyland todo empezó con una aspiradora, Noo-Noo. ¿También ha cruzado?'),
    ('left', 'Todavía no. Si la ves, no la enchufes.'),
    ('right', 'Anotado. ¿Y qué hacemos con tanto oro?'),
    ('left', 'El oro es para armas y mejoras. Cada humano infectado que caiga deja su muestra; con ellas haremos la cura antes de que zarpe el próximo barco.'),
    ('right', 'Entonces a trabajar. Y si alguien me ofrece postre...'),
    ('left', '...lo rechazas con los cuernos. ¡Adelante!'),
]
GUIONES = [PANTANO, CIUDADELA, PUERTO]
assert all(len(g) == 14 for g in GUIONES)
assert all(len(t) <= 170 for g in GUIONES for _, t in g), max(len(t) for g in GUIONES for _, t in g)

if __name__ == '__main__':
    d = json.load(open(R + '/orig.json'))
    d['name'] = 'Llegada por escenario (v24j)'
    d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
    d['portraits']['right'].update(model='tauren', name='TAUREN')
    L = [m for g in GUIONES for m in g]
    d['messages'] = [{'id': f'message-{i + 1}', 'speaker': s, 'text': t, 'presentation': 'wide'}
                     for i, (s, t) in enumerate(L)]
    json.dump(d, open(R + '/v24j.json', 'w'), ensure_ascii=False, indent=1)
    print(len(L), 'mensajes')
