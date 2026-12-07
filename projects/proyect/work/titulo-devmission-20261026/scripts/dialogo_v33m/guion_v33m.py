#!/usr/bin/env python3
"""v33m (07/12/2026): historia del viaje de 13 escenarios.

Leon: "crear la historia y darla rework con el nuevo mapeado, tanto al matar a los jefes como las iniciales al entrar al
mapa, y otro nuevo, agregaremos dialogos al momento que salen los enemigos tambien, igual que los dialogos que se dan al
matar a los jefes". Elegido por Leon: la charla nueva sale al aparecer los jefes de cada wave; el arco lleva a la Torre
(sede de EVO y antena de Typhon), revelada en el Altar de Terrallende.

- Llegada: 14 diálogos de 14 páginas, por orden de viaje (Esc_DlgEsc): juego 1 = Swamped, Ciudad, Gold Port, VP, ESD;
  juego 2 = Costa, Grom, Pandaren, Overcraft, Altar; juego 3 = Zona militar, Yetix, Torre y epílogo (páginas 42-55).
- Charlas (cuadro de v30d): por posición de viaje y wave, una al aparecer los jefes (t 1) y otra al morir los dos (t 0);
  3 frases de 4 renglones de 40. 12 escenarios × 3 waves y la Torre × 10 = 46 waves, 92 charlas.
- Los jefes de la Torre que imitan a personas reales no se nombran: son «copias» de natilla de cada piso. Sólo el Cuy
  Mágico lleva nombre.
Celdas: 0 Tauren, 1 Cairne, 2 Ivan, 3 Fénix, 4 Invoker, 5 Soldado, 6 Lob, 7 Yetix, 8 Shinigami.
Uso: guion_v33m.py RAIZ_COPIA_DIALOGUE_SYSTEM (escribe RAIZ/v33m-{1,2,3}.json, v33m-paginas.json y v33m-charlas.json)
"""
import json
import sys

TA, CA, IV, FX, IN, SO, LO, YE, SH = range(9)
NOMBRE = ['TAUREN', 'CAIRNE', 'IVAN', 'FÉNIX', 'INVOKER', 'SOLDADO', 'LOB', 'YETIX', 'SHINIGAMI']

# ---------------------------------------------------------------- Llegada
PANTANO = [
    (TA, 'Anciano Cairne, este pantano huele peor que de costumbre. Y eso que ya olía a pescado de la semana pasada.'),
    (CA, 'Huele a natilla, joven. Natilla tubby, de un mundo llamado Tubbyland. Una grieta la ha escupido aquí, barril a barril.'),
    (LO, "Natilla o no, aquí huele a presa. Mur'guls, nagas... y algo dulce que les corre por la sangre."),
    (CA, 'Esa cosa dulce es Evo. No sólo enferma: aprende. Cada bocado vuelve a los nagas más listos y más fuertes.'),
    (TA, '¿Una natilla que aprende? Yo llevo años entrenando y sigo sin aprender a cocinar.'),
    (IV, 'Por eso Cairne nos llamó a todos. Ningún guerrero solo puede con algo que se adapta a cada golpe.'),
    (YE, '¿A todos? Yo vine porque me prometieron frío. Esto es una sopa caliente con mosquitos.'),
    (CA, 'Anoche los espíritus me mostraron una torre que toca las nubes, en una ciudad lejana. Allí llega lo que alimenta la grieta.'),
    (TA, '¿Una torre? ¿Y tiene ascensor, o subimos a pie como siempre?'),
    (CA, 'A pie, y piso por piso. Antes hay que seguir el rastro de la natilla de pueblo en pueblo y juntar muestras para la cura.'),
    (LO, 'Muestras, torre... Yo sólo oí «cazar». Que salgan de tres en tres, que yo los cuento.'),
    (CA, 'Vendrán en tandas y cada jefe llamará a los suyos. Evo los sube de rango: común, élite y al final jefe. Que no os toquen.'),
    (TA, 'Tranquilo, anciano. Yo sólo como hierba.'),
    (CA, 'Eso dijiste del pastel de la última feria. ¡Adelante!'),
]
CIUDAD = [
    (TA, 'Anciano, otra vez los peruanos. Están en la plaza, saludando y pidiendo entrar en el grupo.'),
    (CA, 'Esta vez es distinto. Mírales los ojos: blancos como la natilla. Evo ha llegado a la ciudad.'),
    (IN, '¿Peruanos? Esperaba un rival digno de mis esferas, no una fiesta de barrio.'),
    (SO, 'Y no vienen solos: los brasileños cruzaron la frontera para la fiesta. Mismo postre, mismos ojos blancos.'),
    (CA, 'Alguien montó un puesto en el mercado: «Postre importado, receta secreta». Eran los barriles de la grieta.'),
    (TA, 'Una cola de horas por un postre gratis... Eso sí me lo creo. Yo también habría hecho cola.'),
    (SO, 'Lo raro es quién lo atendía: gente con un emblema de tres letras, E-V-O. Los Militares llevamos años contra ellos.'),
    (CA, 'Los Evolucionistas. Tomaron la vieja fábrica de natilla de Tubbyland para convertirla en armas.'),
    (TA, '¿Armas de natilla? ¿Qué disparan, flanes?'),
    (SH, 'Disparan a sus propios vecinos. Las almas de esta ciudad ya hacen cola... pero no para el postre.'),
    (IN, 'Mirad tras los tejados: una torre en obras con tres letras en la cima. ¿No es la de tus visiones, anciano?'),
    (CA, 'Es ella. Pero sus puertas están selladas y su poder viene de lejos. Primero hay que cortar la natilla en cada pueblo.'),
    (SO, 'Entonces la marcamos en el mapa y volveremos con tanques. Primero, la plaza.'),
    (CA, 'Primero la cura, luego el grupo. ¡Que los ancestros nos guíen!'),
]
PUERTO = [
    (TA, 'Gold Port, anciano. Barcos, oro, mercaderes... y nadie regateando. Mala señal.'),
    (SO, 'Peor que mala. Esos rasos y fusileros forman como una guarnición de verdad. Alguien los entrenó con natilla de por medio.'),
    (CA, 'Los mercaderes compraron un cargamento de «crema de Tubbyland» a un capitán sin nombre. La vendieron como postre de reyes.'),
    (TA, 'Déjame adivinar: el capitán llevaba un emblema de tres letras.'),
    (SO, 'E-V-O, bordado en la vela. Prueban la natilla en cada pueblo para ver en quién evoluciona mejor.'),
    (FX, 'Y sus barcos zarpan desde la ciudad de la torre. Esta ruta es la vena por donde corre la natilla.'),
    (TA, '¿Y los motores de asedio? No me digas que el motor también comió natilla.'),
    (SO, 'El motor no, pero el que lo conduce sí. Y los grifos de arriba son apoyo aéreo. Primero los que disparan.'),
    (FX, 'Del cielo me encargo yo. Ningún grifo vuela más alto que el fuego.'),
    (CA, 'Cuanto más dura la batalla, más grandes salen sus jefes: Evo aprende de cada caído.'),
    (TA, 'Dicen que en Tubbyland todo empezó con una aspiradora, Noo-Noo. ¿También ha cruzado?'),
    (SO, 'Todavía no. Y si la ves, no la enchufes. Es una orden.'),
    (CA, 'El oro es para armas y mejoras. Cerremos este puerto y que no zarpe un barril más.'),
    (SO, 'Entonces, en marcha. ¡Formación y adelante!'),
]
ALDEA = [
    (TA, 'Anciano, ¿qué hacemos en una aldea que no sale en ningún mapa? Casi me pierdo tres veces buscando la entrada.'),
    (CA, 'Por eso sigue en pie, joven. En su centro está el Pozo del Sol, cuya luz cura a quien lo protege.'),
    (FX, 'Pero mirad su luz: brilla morada. Yo nací de un fuego como ése, y ahora está enfermo. Lo siento arder mal.'),
    (TA, '¿Morado? Eso no es luz de sol. Eso es natilla tubby con mala digestión.'),
    (FX, 'Casi. La grieta no se cerró: ahora salen demonios, y Evo se les ha metido dentro. Su magia está pudriendo el pozo.'),
    (SH, 'Demonios... Sus almas no van a ningún sitio, vuelven al vacío. Al menos no dejan papeleo.'),
    (CA, 'Los manda Vulcanus, un señor del fuego y cliente de EVO. Quiere la magia del pozo para que Evo evolucione más deprisa.'),
    (IN, '¿Un señor del fuego? Que traiga su lava. Yo traeré un sol entero.'),
    (FX, 'La aldea está partida en tres y los demonios entran por el oeste. Primero esta zona, luego el este y al final el centro.'),
    (TA, '¿Y si dejo alguno vivo para después? Por cortesía.'),
    (CA, 'Entonces no cruzamos. Mientras quede un demonio en pie, el camino a la zona siguiente sigue cerrado.'),
    (SH, 'Ya me encargo de que no quede ninguno. Es mi especialidad.'),
    (FX, 'Si Vulcanus cae, el pozo brillará dorado y su luz nos dirá adónde va la natilla después. Yo lo encenderé.'),
    (CA, 'Y nada de lavarte los cuernos en él, joven. ¡Adelante!'),
]
BOSQUE = [
    (TA, 'La luz del pozo nos trajo a un bosque con árboles que caminan. Anciano, ése de ahí me ha mirado mal.'),
    (CA, 'Es un Anciano, joven, el corazón de este bosque. Los elfos de la noche lo cuidan desde hace siglos.'),
    (IV, 'Mis primos lejanos. Pero mirad sus ojos: brillan blancos, no plateados. Evo también llegó a sus lunas.'),
    (LO, 'Y a sus raíces. Huele dulce bajo la tierra. Alguien ha regado este bosque con natilla.'),
    (SO, 'EVO. Quieren que el Anciano crezca enfermo y les sirva de antena viva, como la torre de la ciudad.'),
    (TA, '¿Un árbol con antena? Al menos tendríamos cobertura en medio del bosque.'),
    (CA, 'Si el Anciano cae, la grieta echará raíces en Azeroth. Aquí la misión es protegerlo, no sólo vencer.'),
    (FX, 'Lo rodearé de fuego si hace falta... con cuidado de no quemarle las hojas.'),
    (IV, 'Shandris, la general de los centinelas, también ha probado la natilla. Será la más difícil de mirar.'),
    (LO, 'Druidas que se vuelven osos, dríades, hipogrifos... Esta cacería va en las dos direcciones.'),
    (TA, 'Mientras ninguno se vuelva pastel de feria, yo aguanto.'),
    (IN, 'Los druidas cambian de forma. Yo cambio de hechizo. Veremos quién se adapta mejor.'),
    (CA, 'Que ningún enemigo toque al Anciano. Cada muestra de este bosque nos acerca a la cura.'),
    (IV, 'Por los bosques y por los que aún pueden volver. ¡Adelante!'),
]
COSTA = [
    (TA, '¿Anciano? ¿Seguimos vivos? El barco de los elfos se hundió más rápido que mi cena de anoche.'),
    (CA, 'Estamos en la costa. Algo enorme tiró del casco desde abajo. Los del agua también han probado la natilla.'),
    (YE, '¡Arena, sol y treinta grados! Me estoy derritiendo. ¿Quién eligió este destino?'),
    (IN, 'El mar, Yetix. Murlocs, makruras, nagas y tortugas. EVO tiró al agua sus barriles sobrantes y la marea hizo el resto.'),
    (TA, '¿Natilla con agua salada? Eso no hay quien se lo coma.'),
    (CA, 'Se la comieron los peces, y los murlocs a los peces. Ahora salen del agua con Evo dentro y marchan como un ejército.'),
    (SO, '¡Eh! Ese trasto que humea en la playa es un transporte de los Militares. Mi gente cruzó la grieta persiguiendo a EVO.'),
    (TA, 'Entonces son de los nuestros. ¿Y ese cielo raro sobre el mar? ¿Va a llover natilla?'),
    (SO, 'Tormentas de radiación. Pero éstas huelen a Typhon, el gemelo de la tormenta. Alguien las está llamando.'),
    (YE, '¿Una tormenta? Por fin algo fresco. ¿Trae granizo?'),
    (SO, 'Trae problemas. El transporte llevaba munición, medicinas y un mapa: la torre en rojo y una ruta por los Baldíos.'),
    (IN, 'Entonces el plan es sencillo: los del mar caen, el transporte vuela y yo me llevo el mérito.'),
    (YE, 'Y yo me llevo la sombra de esa palmera.'),
    (CA, 'Salen del agua por tandas y sus jefes surgen de las olas. Lejos de la orilla. ¡Adelante!'),
]
GROM = [
    (TA, '¡Los Baldíos, anciano! Tierra roja, polvo y viento. Casi huele a casa.'),
    (CA, 'Mulgore está tras esas colinas, joven. Por eso me duele ver lo que ha llegado hasta aquí.'),
    (LO, 'Una arena de combate. Gradas, sangre seca y gritos... Me gusta este sitio.'),
    (CA, 'Es la arena de Grom. Aquí los guerreros de los Baldíos se ganaban su nombre. Ahora se lo gana la natilla.'),
    (SO, 'El mapa del transporte lo dice: EVO la vende aquí como «fuerza de campeón». Un trago antes de cada combate.'),
    (TA, '¿Una bebida que te hace campeón? Ni yo me la tomaría... bueno, una vez.'),
    (CA, 'Centauros, razormane, harpías y ogros Stonemaul se la bebieron. Ninguno ha perdido desde entonces.'),
    (IV, 'Porque Evo aprende en cada pelea. Esta arena es su escuela, y nosotros somos el examen final.'),
    (LO, 'Entonces que suenen los tambores. Yo nunca pierdo una cacería en casa ajena.'),
    (FX, 'El cielo también está tomado: un wyrm de tormenta vuela sobre la arena. Huele a lo mismo que la costa.'),
    (TA, '¿Y el premio del campeón? Dime que hay comida.'),
    (CA, 'Hay muestras para la cura, y respuestas: la natilla de aquí llega en barriles con sello pandaren.'),
    (TA, '¿Pandaren? ¿Los de la cerveza? Ese viaje sí me gusta.'),
    (CA, 'Antes gana tu nombre en esta arena, joven. ¡Por los ancestros de los Baldíos, adelante!'),
]
PANDAREN = [
    (TA, '¡Pandaren! Barriles por todas partes y olor a cerveza de arroz. Anciano, creo que he muerto y esto es el paraíso.'),
    (CA, 'Mira mejor, joven. En la mitad de esos barriles hay natilla. Los maestros cerveceros la mezclaron en su brebaje.'),
    (TA, '¿Natilla con cerveza? Eso... no suena tan mal. Bueno, sí: suena a Evo.'),
    (SH, 'Y hay algo peor tras los muros. El santuario de este valle guardaba almas viejas. Ya no las guarda.'),
    (IV, 'Lo siento desde aquí: muertos, demonios y draeneis caídos. Alguien rompió el sello del santuario.'),
    (CA, 'Lo rompieron los pandaren, borrachos de Evo. Primero los calmamos a ellos; luego entramos al santuario.'),
    (LO, 'Pandas, hidras, furbolgs y un dragón de bronce. Esto es un zoológico con malas pulgas.'),
    (SH, "Dentro mandan una sombra de Sylvanas y un eco de Kel'Thuzad. Las almas de allí me pertenecen."),
    (TA, '¿Y el señor del foso? He visto su silueta. Es más grande que el comedor de la ciudad.'),
    (SH, 'Más grande, más viejo y más hambriento. Pero las almas grandes caen igual: sólo hacen más ruido.'),
    (IN, 'Muertos que se levantan, demonios infectados... Evo ya no distingue entre vivos y muertos.'),
    (CA, 'Por eso cada muestra de este valle vale doble. Primero el valle pandaren y después, el santuario.'),
    (TA, 'Prometo no probar la cerveza. Al menos hasta que acabemos.'),
    (CA, 'Ni después, joven. ¡Adelante!'),
]
OVERCRAFT = [
    (LO, 'Este bosque esconde algo. Huele a hierro, a humo... y a natilla recién hecha.'),
    (TA, '¿Recién hecha? ¿Hay una cocina por aquí?'),
    (SO, 'Hay un laboratorio. Los registros del santuario nos traen aquí: un taller de EVO oculto bajo los árboles.'),
    (CA, 'Aquí probaban la natilla en las criaturas del bosque antes de enviarla al resto de Azeroth.'),
    (IN, 'Furbolgs, sátiros, arañas, treants venenosos... Una colección entera de sujetos de prueba. Qué falta de ética.'),
    (TA, '¿Sátiros? ¿Los que roban almas? Shinigami, eso es competencia desleal.'),
    (SH, 'Desleal y mal hecha. Roban almas sin papeles. Yo me encargo de devolverlas a su sitio.'),
    (LO, 'Y en lo alto de la colina duerme un dragón verde. Huele a sueños... y a fiebre.'),
    (CA, 'Los dragones verdes guardan el Sueño Esmeralda. Si Evo entró en sus sueños, nos dirá adónde va la natilla.'),
    (FX, 'O nos quemará a todos mientras sueña. Lo vigilaré desde el aire.'),
    (SO, 'En el laboratorio habrá registros: rutas, clientes, envíos. Quiero cada papel antes de que lo quemen.'),
    (TA, 'Yo quiero la nevera del laboratorio. Para estudiarla, claro.'),
    (IN, 'Los registros, el dragón y el laboratorio. Por ese orden. Que empiece la clase.'),
    (CA, 'Que ningún sujeto de prueba quede suelto. ¡Adelante!'),
]
ALTAR = [
    (TA, '¿Dónde estamos? El cielo es verde, el suelo flota y nada huele a comida.'),
    (CA, 'En Terrallende, joven. Los registros del laboratorio mandaban la natilla por un portal hasta este altar.'),
    (IV, 'Y lo custodian elfos de sangre, mi pueblo. EVO les prometió el poder del altar a cambio de vigilarlo.'),
    (FX, 'Y demonios viles, orcos viles y nagas. Todos sirven a quien manda aquí.'),
    (IV, "Kael'thas, mi príncipe, e Illidan. Si Evo los tiene, ya no son quienes eran. Me toca a mí devolverles la luz."),
    (TA, '¿Y para qué quieren un altar en un mundo roto? ¿Para rezarle a la natilla?'),
    (CA, 'Para escuchar. Mirad cómo late: este altar no crea el poder, lo recibe. Algo al otro lado de la grieta lo alimenta.'),
    (SH, 'Lo oigo en las almas de este sitio. Todas repiten un nombre: Typhon, el gemelo de la tormenta.'),
    (SO, 'El de las tormentas de la costa. Y donde va Typhon va Pazuzu. EVO sólo es su mensajero.'),
    (IN, 'Y el altar no es el final de la línea. Desde aquí la señal viaja a Azeroth... hasta la torre de la ciudad.'),
    (CA, 'Así que la torre de mis visiones es su antena. Mientras siga en pie, Typhon puede alimentar a Evo desde lejos.'),
    (TA, 'Entonces tumbamos el altar y luego la torre. Como quien recoge la mesa después de cenar.'),
    (FX, 'Sus magos de sangre roban hechizos. Si alguien cae, yo lo levanto: para eso renazco.'),
    (IV, 'Por mi pueblo y por todos los que cayeron desde el pantano. ¡Adelante!'),
]
BASE = [
    (TA, '¿Y esto? Muros, torres, polvorines, tanques... Parece el patio de juegos de un general con demasiado presupuesto.'),
    (SO, 'Es mi base. Los Militares la levantamos al cruzar la grieta para cazar a EVO desde Azeroth.'),
    (CA, 'Para llegar a la torre necesitamos tus tanques, soldado. Y aquí hay demasiado silencio para un cuartel.'),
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
    (TA, '¡Pingüinos! Cientos de pingüinos con casco, hachas y cohetes cruzando el campo. ¿Desde cuándo van a la guerra?'),
    (YE, 'Desde que probaron la natilla. Vienen de la Base Helada, mi casa. Eran mis vecinos... y ahora marchan como un ejército.'),
    (SO, 'EVO les vendió su receta para el frío. Van armados hasta el pico.'),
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
    (CA, 'Y nada de adoptar un pingüino de mascota. Con los tanques llegaremos a la torre. ¡Adelante!'),
]
TORRE = [
    (TA, 'Volvemos a la ciudad, anciano. Y la torre ya no está en obras: llega hasta las nubes.'),
    (CA, 'Es la sede de EVO en Azeroth y la antena de Typhon. Cada piso es un mundo que Evo ha copiado.'),
    (SO, 'Cinco tramos, según los registros: el pueblo, el bosque, el hielo, el laberinto y el santuario de la cima.'),
    (TA, '¿Cinco pisos sin ascensor? Voy a llegar arriba sin piernas.'),
    (IN, 'Fijaos en las caras de los guardianes. Evo copió a los de los carteles, la tele y los memes de la ciudad.'),
    (SH, 'Copias sin alma. Natilla con forma de persona famosa. Ni siquiera saben a quién imitan.'),
    (TA, '¿Voy a pelear contra los de la tele? Mi madre no se lo va a creer.'),
    (CA, 'No luches contra la cara, joven, sino contra lo que lleva dentro. Detrás de cada copia está Evo.'),
    (YE, 'Hay un piso de hielo. Por fin. Ése me lo pido.'),
    (LO, 'Y uno de bosque. Ése es mío. A los demás los cazo en el laberinto.'),
    (FX, 'En la cima, el santuario. Allí duerme la mascota de EVO: un cuy que bebió la natilla más pura de todas.'),
    (TA, '¿Un cuy? ¿Un cuy mágico? Anciano, si ése es el jefe final, quiero hablar con el guionista.'),
    (SO, 'Cada piso que limpiemos abre la puerta del siguiente. Si la antena cae, Typhon se queda sin voz en Azeroth.'),
    (CA, 'Todos juntos, como desde el pantano. ¡Que los ancestros nos guíen hasta la cima!'),
]
EPILOGO = [
    (TA, '¡La antena se apagó! Se acabó el zumbido. ¿Ganamos? ¿Ya puedo volver a comer postre?'),
    (CA, 'Cortamos la señal, joven. Mirad las muestras: nagas, peruanos, humanos, demonios, elfos, bestias, muertos y pingüinos.'),
    (IV, "Kael'thas descansa. Y mi pueblo, por fin, puede volver a mirar al sol."),
    (YE, 'Y mis pingüinos ya no coquetean con nadie. Bueno... casi nadie.'),
    (CA, 'Pero al caer la torre, algo al otro lado de la grieta gritó. Typhon ya sabe que existimos.'),
    (SH, 'Lo sentí al segar al cuy. Antes de irse, su alma dijo otro nombre: Pazuzu. Los gemelos vienen juntos.'),
    (SO, 'EVO sólo era el mensajero, y la torre su altavoz. La fuente está en Tubbyland, en la vieja fábrica de natilla.'),
    (TA, 'O sea, que tumbamos la tienda... y la tienda era una sucursal.'),
    (IN, 'Una sucursal con muchas sorpresas. Admito que fue una gira entretenida.'),
    (LO, 'Y la próxima cacería será al otro lado de la grieta. No pienso perdérmela.'),
    (FX, 'Con estas muestras haremos la primera cura. Pero mientras la grieta siga abierta, no basta.'),
    (SO, 'Hay que cruzar la grieta y llegar a la fábrica. Los Militares pondremos los tanques.'),
    (CA, 'Esto no ha sido el final, amigos: apenas es el comienzo.'),
    (TA, 'Entonces me llevo provisiones. Hoy Azeroth respira; mañana, Tubbyland.'),
]

# Bloques de 14 páginas por juego, en orden de viaje (Dlg_Abrir de v33m).
JUEGOS = {1: [PANTANO, CIUDAD, PUERTO, ALDEA, BOSQUE],
          2: [COSTA, GROM, PANDAREN, OVERCRAFT, ALTAR],
          3: [BASE, CAMPO, TORRE, EPILOGO]}

# ---------------------------------------------------------------- Charlas
# CHARLAS[posición de viaje] = [ (al aparecer los jefes, al morir los dos), ... una por wave ]
CHARLAS = [
    # 0 Swamped: atracador y lanzasombras mur'gul / mirmidón naga y serpiente alada / tortuga dragón y guardia real naga
    [([(TA, 'Un murloc con saco y otro con bastón negro. ¿Vienen a robarnos el almuerzo?'),
       (LO, 'El atracador roba y el lanzasombras ciega. Yo muerdo primero al de las sombras.'),
       (CA, 'Son los primeros jefes de Evo. Mirad cómo llaman a los suyos: que no os rodeen.')],
      [(TA, '¡Dos peces menos! El atracador casi se lleva mi almuerzo.'),
       (CA, 'No los subestimes: Evo les dio una fuerza que no es suya. Cada muestra nos acerca a la cura.'),
       (LO, 'Su sangre sabía a algas... La próxima vez dejadme el primer mordisco.')]),
     ([(IV, 'Una serpiente alada en el aire y un mirmidón en el agua. Cuidado con el veneno.'),
       (TA, '¿Ese mirmidón tiene seis brazos? Así cualquiera come con dos y le sobran cuatro.'),
       (CA, 'Primero la serpiente: desde el aire nos ve a todos.')],
      [(IV, 'La serpiente escupía veneno desde el aire. Sin mis rayos aún estaríamos esquivando.'),
       (TA, 'Y el mirmidón soltó el tridente. Seis brazos y ninguno para defenderse.'),
       (CA, 'Las nagas guardan el corazón del pantano. Lo que viene es más antiguo y más duro.')]),
     ([(YE, '¡Una tortuga dragón! Por fin algo con caparazón frío... ah, no, está caliente.'),
       (CA, 'Y la guardia real de las nagas la escolta. Son los últimos del pantano.'),
       (LO, 'Al caparazón no se le muerde: se le da la vuelta. Ayudadme a empujar.')],
      [(YE, '¡Uf! Esa tortuga tenía el caparazón más duro que el hielo de mi casa.'),
       (CA, 'El pantano respira. Pero los barriles siguieron el río... hacia la ciudad.'),
       (TA, '¿La ciudad de los peruanos? Ay, anciano. Ya me están saludando desde aquí.')])],
    # 1 Ciudad: peruano obrero y su compañera / peruano tanque y Matías / los dos grandotes (Ciudad y Brasil)
    [([(TA, 'Ahí vienen dos jefes con casco de obra. ¿Vienen a construir algo?'),
       (SO, 'Vienen a derribar. Él levanta barricadas y ella las defiende. Rompedlas primero.'),
       (IN, 'Barricadas contra meteoritos. Qué tierno.')],
      [(SO, 'Barricadas abajo. Estos peruanos pelean como una cuadrilla entrenada.'),
       (SH, 'Sus almas se fueron cantando. Es la primera vez que me pasa.'),
       (CA, 'Evo los organiza, soldado. Y el puesto del mercado sigue abierto. Seguid.')]),
     ([(TA, '¡Un peruano tanque! Ése sí que ha comido postre de más.'),
       (SO, 'Y Matías detrás, dirigiendo. Si cae el que manda, el tanque se queda quieto.'),
       (SH, 'Matías... Su alma ya está medio fuera. Sólo la natilla la sujeta.')],
      [(TA, 'El tanque se sentó en medio de la plaza y ya no se levanta. Como yo después de comer.'),
       (IN, 'Y Matías dejó de dar órdenes. Por fin, silencio.'),
       (CA, 'Mirad el puesto: el emblema E-V-O y una caja vacía con rumbo a Gold Port.')]),
     ([(SO, 'Los dos grandotes de la ciudad. Uno es de aquí y el otro vino de Brasil para la fiesta.'),
       (TA, '¿De Brasil? ¿Traen samba? Dime que traen samba.'),
       (IN, 'Traen puños del tamaño de mi cabeza. Bailad lejos de ellos.')],
      [(TA, '¡Se acabó la fiesta! Los dos grandotes al suelo y ni una samba.'),
       (SO, 'La caja del puesto tenía un sello de barco: Gold Port. Ahí va la natilla después.'),
       (CA, 'La torre del horizonte nos esperará. Primero, el puerto. ¡En marcha!')])],
    # 2 Gold Port: soldado raso y fusilero / hechicera y caballero dragón / jinete de grifo y motor de asedio
    [([(SO, 'Un soldado raso y un fusilero al mando. Forman en línea como los míos.'),
       (TA, '¿Y si les ofrezco un postre para que rompan filas?'),
       (SO, 'Ya comieron postre. Por eso están así. Cubríos y avanzad por los flancos.')],
      [(SO, 'Línea rota. Sin sus cabos, los rasos no saben ni hacia dónde disparar.'),
       (FX, 'Los barcos del puerto sueltan amarras. Quieren huir con la carga.'),
       (CA, 'Que no zarpe ni uno. Cada barril que sale es un pueblo enfermo.')]),
     ([(IV, 'Una hechicera y un caballero dragón. Esa magia no la aprendió en ninguna academia.'),
       (FX, 'El dragón es mío. Fuego contra fuego.'),
       (CA, 'Evo aprende de cada caído: sus jefes salen más duros con cada wave.')],
      [(FX, 'El caballero bajó de su dragón. Mi fuego quema más.'),
       (IV, 'Y la hechicera soltó su último conjuro. Era casi elegante.'),
       (TA, 'Elegante o no, ya no echará hechizos sobre mi comida.')]),
     ([(SO, 'Un jinete de grifo arriba y un motor de asedio abajo. Apoyo aéreo y artillería.'),
       (TA, '¿El motor también comió natilla?'),
       (SO, 'El que lo conduce sí. Primero el grifo: desde arriba lo ve todo.')],
      [(SO, 'Artillería callada y cielo limpio. Gold Port es nuestro.'),
       (FX, 'Y la vela con E-V-O arde en el mástil del capitán. Que se vea desde el mar.'),
       (CA, 'Su ruta pasa por una aldea escondida, junto a un pozo de luz. Allí vamos.')])],
    # 3 VP: acechador vil y guardia vil / bruja caída y Reina del Sufrimiento / demonio guardián y Vulcanus
    [([(FX, 'Un acechador vil y un guardia vil. Huelen a la grieta.'),
       (SH, 'Demonios de verdad. Sus almas no valen nada, pero pelean como si valieran.'),
       (CA, 'Si caen, la zona del este se abre. Ni un paso atrás.')],
      [(FX, 'El oeste está limpio. El pozo late un poco menos morado.'),
       (TA, '¿Ya podemos pasar al este? Prometo no dejar ninguno por cortesía.'),
       (CA, 'Adelante. El camino se abre.')]),
     ([(SH, 'Una bruja caída y la Reina del Sufrimiento. Ese nombre me lo apunto.'),
       (IN, 'Una reina, nada menos. Que traiga su corona: le haré juego con un sol.'),
       (FX, 'Sus hechizos pudren la luz del pozo. No las dejéis acercarse.')],
      [(SH, 'La reina sufrió lo justo. Su alma vuelve al vacío.'),
       (FX, 'El pozo ya brilla entre morado y dorado. Falta el centro.'),
       (CA, 'Y allí espera Vulcanus. Al centro, todos juntos.')]),
     ([(FX, 'Vulcanus en persona, con su demonio guardián. El señor del fuego viene a por el pozo.'),
       (IN, 'Un señor del fuego. Por fin un público a mi altura.'),
       (CA, 'Es cliente de EVO: compró Evo para quemar Azeroth más rápido. Que no toque el pozo.')],
      [(FX, '¡El pozo brilla dorado otra vez! Siento su luz como la mía.'),
       (CA, 'Hemos tumbado al cliente, pero no a la tienda. La luz señala un bosque al norte.'),
       (TA, '¿Un bosque? Por fin algo de hierba de verdad.')])],
    # 4 ESD: druida de la zarpa y Shandris / dríade y gigante de la montaña / jinete de hipogrifo y quimera
    [([(IV, 'Una druida de la zarpa y Shandris, la general de los centinelas. Evo la tiene.'),
       (LO, 'Shandris dispara desde lejos. Yo me acerco por las sombras.'),
       (CA, 'Que ninguno llegue al Anciano. Protegedlo primero.')],
      [(IV, 'Shandris ha caído. Cuando la cura esté lista, quizá pueda volver.'),
       (TA, 'El Anciano sigue en pie. Y creo que me ha dado las gracias con una rama.'),
       (CA, 'Sus raíces todavía huelen a natilla. Seguid protegiéndolo.')]),
     ([(LO, 'Una dríade y un gigante de la montaña. El gigante arranca árboles para lanzarlos.'),
       (TA, '¿Y si arranca al Anciano? ¡Eso no se lanza!'),
       (FX, 'Lo frenaré con fuego, con cuidado de no quemar el bosque.')],
      [(LO, 'El gigante cayó como un árbol viejo. Buena caza.'),
       (IV, 'Y la dríade dejó de correr. Sus raíces vuelven a la tierra.'),
       (CA, 'El Anciano respira mejor. Queda lo que vuela.')]),
     ([(FX, 'Un jinete de hipogrifo y una quimera. Vienen del cielo, a por la copa del Anciano.'),
       (IN, 'Dos cabezas en una quimera. El doble de blancos para mis esferas.'),
       (CA, 'Que no lleguen a las ramas. Aguantad un poco más.')],
      [(IV, 'El bosque es libre. Los centinelas que quedan bajan el arco.'),
       (LO, 'Y nos dan un barco para cruzar el mar. Huele a resina y a sal.'),
       (CA, 'El mar nos llevará adonde llegaron los barriles perdidos. Zarpamos.')])],
    # 5 Costa: gigante marino cazador e hidra anciana / bruja del mar y espectro / behemoth y guardia real naga
    [([(YE, '¡Un gigante marino y una hidra anciana! Salen del agua chorreando.'),
       (SO, 'Ésos hundieron nuestro barco. Hoy les toca a ellos.'),
       (IN, 'Tres cabezas de hidra, tres meteoritos. Matemáticas sencillas.')],
      [(YE, 'La hidra se quedó sin cabezas. Ninguna de las tres pidió perdón.'),
       (SO, 'He recuperado la radio del transporte. Hay mensajes de los Militares hacia los Baldíos.'),
       (CA, 'Seguid. Quedan más saliendo de las olas.')]),
     ([(IN, 'Una bruja del mar y un espectro de las profundidades. Esa niebla no es natural.'),
       (SH, 'El espectro trae almas ahogadas. Todas saben a sal.'),
       (YE, 'Y la bruja llama a la tormenta. Ojalá traiga granizo.')],
      [(SH, 'Las almas ahogadas ya descansan. Se acabó la niebla.'),
       (SO, 'Pero la tormenta sigue. Huele a Typhon, os lo digo yo.'),
       (CA, 'Alguien la llama desde lejos. Lo descubriremos.')]),
     ([(YE, '¡Un behemoth del tamaño de un barco! Y la guardia real naga lo escolta.'),
       (TA, 'Ése no se come en una sentada. Ni en tres.'),
       (SO, 'Todo el fuego al behemoth. Si cae, la costa es nuestra.')],
      [(SO, 'La costa es nuestra. El transporte puede volar otra vez.'),
       (YE, 'Por fin nos vamos. Esta arena me estaba cocinando los pies.'),
       (CA, 'El mapa marca los Baldíos. Allí venden la natilla como bebida de campeones.')])],
    # 6 Grom: ogro Stonemaul y reina harpía / mago Stonemaul y gran médico brujo / wyrm de tormenta y jefe Stonemaul
    [([(LO, 'Un ogro Stonemaul y la reina harpía. El público ruge.'),
       (CA, 'Esos ogros fueron campeones de esta arena. Ahora pelean con la fuerza de Evo.'),
       (TA, '¡Que suene el gong! Primer combate.')],
      [(TA, '¡Primer combate ganado! ¿Dónde está mi medalla?'),
       (LO, 'La reina harpía cayó desde lo alto. Las gradas se callaron.'),
       (CA, 'Sólo era el primero. La arena tiene más campeones.')]),
     ([(IV, 'Un mago Stonemaul y un gran médico brujo. Magia ogra y vudú.'),
       (SH, 'El médico brujo juega con espíritus. Que no se acerque a los míos.'),
       (CA, 'Mantened la distancia: sus maldiciones vuelan lejos.')],
      [(SH, 'El médico brujo ya habla con los espíritus en persona.'),
       (IV, 'Y el mago perdió el duelo de hechizos. No era su día.'),
       (CA, 'Los barriles de las gradas llevan sello pandaren. La natilla vino de allí.')]),
     ([(FX, '¡Un wyrm de tormenta! Y el jefe Stonemaul, el campeón de la arena.'),
       (TA, '¿El campeón? Entonces el combate final es nuestro.'),
       (CA, 'Por los ancestros de los Baldíos. ¡Ganad vuestro nombre!')],
      [(TA, '¡Somos los campeones de la arena de Grom! ¿Hay premio? ¿Hay comida?'),
       (CA, 'Hay muestras para la cura, joven. Y el rastro sigue hasta el valle pandaren.'),
       (TA, '¿El de la cerveza? Anciano, a veces el destino es generoso.')])],
    # 7 Pandaren: hidra antigua y pandaren de tierra / Sylvanas oscura y Kel'Thuzad / demonio de la cripta y señor del foso
    [([(TA, 'Un pandaren de tierra y una hidra antigua. El panda me mira como si le debiera dinero.'),
       (CA, 'Le debes respeto. Ha bebido cerveza con natilla y no sabe lo que hace.'),
       (LO, 'La hidra es mía. Tres cabezas, tres trofeos.')],
      [(TA, 'El pandaren se durmió en pleno combate. Lo entiendo perfectamente.'),
       (SH, 'Y las puertas del santuario se abren. Huele a almas viejas.'),
       (CA, 'Ahí dentro está lo peor de este valle. Entramos.')]),
     ([(SH, "La sombra de Sylvanas y un eco de Kel'Thuzad. Dos almas que se niegan a irse."),
       (IV, "Kel'Thuzad... Ni muerto deja de dar problemas."),
       (SH, 'Dejádmelos a mí. Es hora de que paguen su deuda.')],
      [(SH, 'Deuda saldada. Las dos sombras vuelven al lugar del que nunca debieron salir.'),
       (IN, 'Evo ya entra en los muertos como en casas vacías.'),
       (CA, 'Queda el fondo del santuario. Algo grande respira ahí abajo.')]),
     ([(TA, 'El señor del foso. Ya os dije que era más grande que el comedor.'),
       (SH, 'Y un demonio de la cripta le abre paso. El santuario entero tiembla.'),
       (CA, 'Si el señor del foso sale del valle, ningún pueblo estará a salvo.')],
      [(SH, 'El señor del foso cayó. Su alma era enorme... y muy ruidosa.'),
       (SO, 'Entre los barriles hay registros de envíos. Vienen de un bosque al oeste.'),
       (LO, 'Un bosque con laboratorio. Huelo el hierro desde aquí.')])],
    # 8 Overcraft: sátiro y chamán furbolg / sátiro embaucador y salvaje enfurecido / dragón verde y furbolg Ursa
    [([(LO, 'Un sátiro y un chamán furbolg. Los sujetos de prueba salen a recibirnos.'),
       (IN, 'El chamán cura a los suyos. Primero él, luego el sátiro.'),
       (TA, '¿Y el sátiro? ¿Roba almas o sólo carteras?')],
      [(SH, 'Robaba almas, y mal. Ya las devolví.'),
       (SO, 'Primera caja de registros: envíos de natilla a todo Azeroth.'),
       (CA, 'Seguid buscando. El laboratorio está más adentro.')]),
     ([(IN, 'Un sátiro embaucador y un salvaje enfurecido. Engaño y fuerza bruta.'),
       (LO, 'El salvaje huele a rabia de laboratorio. Lo hicieron así a propósito.'),
       (TA, 'No miréis a los ojos al embaucador. Y no aceptéis nada de comer.')],
      [(TA, 'No acepté nada de comer. Estoy muy orgulloso de mí.'),
       (SO, 'En el laboratorio hay un portal a medio cerrar. Los registros dicen: «Altar, Terrallende».'),
       (CA, 'Antes, el dragón de la colina. Si sueña con Evo, despertará furioso.')]),
     ([(FX, '¡El dragón verde ha despertado! Y un guerrero furbolg Ursa lo protege.'),
       (CA, 'Sus sueños están enfermos. Hay que liberarlo, no sólo vencerlo.'),
       (LO, 'El oso es mío. El dragón, de todos.')],
      [(FX, 'El dragón vuelve a dormir. Su sueño ya no huele a fiebre.'),
       (CA, 'En su último aliento me mostró un altar bajo un cielo verde. Ahí va la natilla.'),
       (SO, 'El portal del laboratorio sigue abierto. Nos lleva a Terrallende.')])],
    # 9 Altar: arquera alta elfa y grunt orco vil / mago de sangre y mirmidón naga / Kael'thas e Illidan
    [([(IV, 'Una arquera alta elfa y un grunt orco vil. Mi pueblo y sus viejos enemigos, en el mismo bando.'),
       (TA, '¿Juntos? Evo hace amigos rarísimos.'),
       (CA, 'El altar los une. Cortemos esa unión.')],
      [(IV, 'La arquera bajó el arco. Que la luz la perdone.'),
       (SH, 'Las almas de este mundo están cansadas. Llevan siglos en guerra.'),
       (CA, 'El altar late más fuerte. Sabe que venimos.')]),
     ([(IV, 'Un mago de sangre y un mirmidón naga. Cuidado: el mago roba hechizos.'),
       (IN, 'Que intente robar los míos. Se le quemarán las manos.'),
       (FX, 'Y el mirmidón guarda el puente. Sin puente no hay altar.')],
      [(IN, 'El mago intentó robarme un meteorito. Se lo devolví en la cara.'),
       (FX, 'El puente está libre. Al otro lado esperan dos siluetas.'),
       (IV, 'Las conozco. Mi príncipe... y el traidor.')]),
     ([(IV, "Kael'thas, mi príncipe, e Illidan. Los dos llevan Evo en los ojos."),
       (FX, "Huelo la llama de un fénix en Kael'thas. Cuidado con su fuego."),
       (CA, 'Detrás de ellos late el altar. Si caen, se acaba la señal de este mundo.')],
      [(IV, "Kael'thas descansa. Que el sol te reciba, mi príncipe."),
       (SH, 'Illidan también. Al irse, su alma susurró un nombre, Typhon, y un lugar: la torre.'),
       (CA, 'La torre es su antena. Pero antes necesitamos los tanques de la base militar.')])],
    # 10 Zona militar: necrófago y demonio de la cripta / banshee y gárgola / abominación y wyrm de escarcha
    [([(SO, 'Un necrófago y un demonio de la cripta en mi patio. Antes eran mis cocineros.'),
       (TA, '¿Los cocineros? ¡Ellos sirvieron la natilla!'),
       (SH, 'Y ahora la llevan dentro. Sus almas ya no están.')],
      [(SO, 'Patio despejado. Descansad, compañeros.'),
       (SH, 'Se fueron tranquilos. Sabían que vendrías.'),
       (CA, 'Sigue, soldado. Tu base te necesita entera.')]),
     ([(SH, 'Una banshee y una gárgola. Ha llegado el alma con mala educación.'),
       (SO, 'La gárgola vigila la torre de radio. Si cae, recuperamos las comunicaciones.'),
       (YE, 'Y vuelvo a oír ese graznido desde el campo. Se acercan.')],
      [(SO, '¡Radio de vuelta! El primer mensaje es de la Base Helada... con mucho graznido.'),
       (SH, 'La banshee se calló al fin. Qué alivio para todos.'),
       (YE, 'Son mis pingüinos. Ya vienen.')]),
     ([(TA, '¡Una abominación! Y un wyrm de escarcha encima del hangar de los tanques.'),
       (SO, 'Hay que sacarlos de ahí sin romper los tanques. Los necesitamos para la torre.'),
       (CA, 'Con cuidado y con fuerza. Las dos cosas a la vez.')],
      [(SO, '¡Los tanques son nuestros! Motores en marcha.'),
       (TA, 'Y el wyrm se quedó congelado en su propio hielo. Qué ironía.'),
       (YE, 'Pero el campo se llena de pingüinos. Y hay uno muy feo con mi cara.')])],
    # 11 Yetix: comandante Aleta y sargento Pico / chamán de la Roca y As del Hielo / pingüino emperador y Yetix
    [([(YE, 'El comandante Aleta y el sargento Pico. Eran mis vecinos más serios.'),
       (TA, '¿Serios? Me acaban de guiñar un ojo.'),
       (SO, 'Que no os distraigan. Coquetean y luego picotean.')],
      [(YE, 'Aleta y Pico, fuera de combate. Que se enfríen tranquilos.'),
       (LO, 'Saben a pescado congelado. No está mal.'),
       (CA, 'Los tanques aguantan. Seguid.')]),
     ([(YE, 'El chamán de la Roca y el As del Hielo. El As vuela mejor que muchos grifos.'),
       (FX, 'Un piloto pingüino. Ya lo he visto todo.'),
       (SO, 'Antiaéreo al As. Al chamán, que no le dé tiempo a curar.')],
      [(FX, 'El As del Hielo aterrizó. Bastante mal, por cierto.'),
       (YE, 'Y el chamán dejó de lanzar piedras. Era un buen vecino.'),
       (CA, 'Sólo quedan el emperador y la copia. Prepárate, Yetix.')]),
     ([(YE, 'El Pingüino Emperador y... yo. La copia de natilla con mi cara.'),
       (LO, '¿A cuál muerdo?'),
       (YE, '¡Al feo! Al que no tiene mi encanto natural.')],
      [(YE, 'Adiós, copia. Ni el calor ni la natilla te hicieron eterno.'),
       (SO, 'Los tanques están listos. Rumbo a la ciudad, rumbo a la torre.'),
       (CA, 'Ha llegado la hora. Que los ancestros nos acompañen hasta la cima.')])],
    # 12 Torre AAA: 5 tramos de 2 waves (pueblo, bosque, hielo, laberinto, santuario); copias sin nombrar; Cuy Mágico
    [([(TA, 'Los guardianes del primer piso. Esas caras las he visto en los carteles de la calle.'),
       (IN, 'Copias de natilla de los carteles. Evo imita lo que más ve la ciudad.'),
       (CA, 'No luches contra la cara: lucha contra lo que lleva dentro.')],
      [(SH, 'Copias sin alma. Se deshacen en natilla y ya.'),
       (TA, '¿Y vuelven a salir? Los carteles de esta ciudad no se acaban nunca.'),
       (CA, 'Vuelven una vez más. Cada piso tiene dos guardianes.')]),
     ([(SO, 'Otra vez las dos copias del pueblo, con los papeles cambiados.'),
       (TA, 'Se han cambiado de sitio para despistarnos. No ha funcionado.'),
       (IN, 'Que prueben otro truco. Éste ya lo vimos.')],
      [(SO, 'Piso del pueblo despejado. La puerta del bosque se abre.'),
       (LO, 'Al fin, un bosque. Esto es mío.'),
       (CA, 'Subimos. Juntos.')]),
     ([(LO, 'Las copias del bosque. Se mueven entre los árboles como si fueran suyos.'),
       (TA, '¿Y si les ofrezco hierba? Es lo que hay en un bosque.'),
       (CA, 'Eso dijiste del pastel de la feria. ¡Pelea!')],
      [(LO, 'Buena caza. Las copias del bosque se deshacen como barro dulce.'),
       (TA, 'Y no he probado ni un poco. Lo juro.'),
       (CA, 'Una vez más y el bosque es nuestro.')]),
     ([(IN, 'Los dos guardianes del bosque, otra vez. Evo no tiene más ideas.'),
       (LO, 'Ni yo más paciencia. Al ataque.'),
       (FX, 'Os cubro desde arriba.')],
      [(FX, 'El bosque arde poco, sólo lo justo. La puerta del hielo se abre.'),
       (YE, '¡Hielo! ¡Por fin, mi piso!'),
       (CA, 'Tuyo es, Yetix. Guíanos.')]),
     ([(YE, 'Las copias del hielo. Evo las hizo resbaladizas, pero el hielo es mi casa.'),
       (TA, '¿Alguien me presta unos patines?'),
       (SH, 'Natilla congelada con forma de persona. Ni frío ni alma.')],
      [(YE, 'Congeladas y rotas. Así se pelea en el hielo.'),
       (TA, 'Parecían helado. No lo eran. Qué decepción.'),
       (CA, 'Te dije que no lo probaras. Una vez más.')]),
     ([(YE, 'Vuelven los del hielo. Esta vez no resbalo.'),
       (SO, 'Mantened la formación. El suelo no perdona.'),
       (IN, 'Yo nunca resbalo. Levito.')],
      [(YE, '¡El hielo es nuestro! La puerta del laberinto se abre.'),
       (SO, 'Un laberinto. Seguid mi voz y no os perdáis.'),
       (TA, 'Si me pierdo, seguid el olor a comida. Ahí estaré.')]),
     ([(SO, 'Los guardianes del laberinto. Aparecen y desaparecen por los pasillos.'),
       (SH, 'Copias, como todos. Pero éstas se esconden bien.'),
       (CA, 'No os separéis. El laberinto quiere dividirnos.')],
      [(SO, 'Uno de los pasillos ya está libre.'),
       (IN, 'Ninguna copia encontró la salida. Yo sí.'),
       (CA, 'Una vez más y salimos del laberinto.')]),
     ([(IN, 'Vuelven los del laberinto, con más luces y más ruido.'),
       (TA, '¿Es un concierto? Me sé la canción.'),
       (SO, 'No cantes. Dispara.')],
      [(SO, 'Laberinto despejado. La última puerta: el santuario.'),
       (FX, 'Siento la antena desde aquí. Late como el altar de Terrallende.'),
       (CA, 'La cima. Todo lo que hemos hecho nos ha traído aquí.')]),
     ([(FX, 'El santuario de la cima. Una bestia de natilla con forma de dinosaurio... y el Cuy Mágico.'),
       (TA, '¿Ése es el jefe final? ¡Es un cuy!'),
       (CA, 'Es la mascota de EVO y bebió la natilla más pura. No te fíes de su tamaño.')],
      [(TA, '¡El cuy cayó! Ah, no... se está levantando otra vez.'),
       (SH, 'Su alma está pegada a la antena. Hay que romper las dos.'),
       (CA, 'Una última vez, amigos. Con todo lo que tenemos.')]),
     ([(IN, 'El Cuy Mágico, ahora con toda la fuerza de la antena. Esto sí es un rival digno.'),
       (SO, 'Todo el fuego al cuy. Si cae, la antena cae con él.'),
       (CA, 'Por el pantano, la ciudad y todos los mundos que cruzamos. ¡Adelante!')],
      [(TA, '¡Se acabó el cuy! Y la torre... ¡la torre se está apagando!'),
       (SH, 'La antena se calla. Al otro lado de la grieta, algo grita de rabia.'),
       (CA, 'Que grite. Hoy Azeroth respira.')])],
]
OLAS = [3] * 12 + [10]
ANCHO, FILAS = 40, 4


def renglones(t):
    filas, f = [], ''
    for w in t.split(' '):
        if f and len(f) + 1 + len(w) > ANCHO:
            filas.append(f)
            f = w
        else:
            f = f + ' ' + w if f else w
    filas.append(f)
    assert len(filas) <= FILAS, (len(filas), t)
    return filas + [''] * (FILAS - len(filas))


for gs in JUEGOS.values():
    assert all(len(g) == 14 for g in gs)
    assert all(len(t) <= 170 for g in gs for _, t in g), max((len(t), t) for g in gs for _, t in g)
assert len(CHARLAS) == 13 and [len(c) for c in CHARLAS] == OLAS
for esc in CHARLAS:
    for par in esc:
        for ch in par:
            assert len(ch) == 3
            for c, t in ch:
                assert 0 <= c <= 8
                renglones(t)

# Rotación de las 3 voces de cada personaje (Hero_NewVoice celda*3 + k), como v30g.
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
    """Por página: (celda que habla, lado, retrato izquierdo, retrato derecho, voz). Igual que v30g."""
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
        if c not in vistos or i == 13:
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
        d['name'] = f'Historia del viaje de 13 (v33m, juego {k})'
        d['portraits']['left'].update(model='paladin', name='CAIRNE', image='reference-x')
        d['portraits']['right'].update(model='tauren', name='TAUREN')
        pg = [p for g in gs for p in paginas(g)]
        L = [m for g in gs for m in g]
        d['messages'] = [{'id': f'message-{i + 1}', 'speaker': pg[i][1], 'text': t, 'presentation': 'wide'}
                         for i, (_, t) in enumerate(L)]
        json.dump(d, open(f'{R}/v33m-{k}.json', 'w'), ensure_ascii=False, indent=1)
        meta[k] = [{'celda': c, 'lado': s, 'izq': a, 'der': b, 'voz': v, 'nombre': NOMBRE[c]} for c, s, a, b, v in pg]
        print(k, len(L), 'mensajes; el más largo', max(len(t) for _, t in L), '; letras', sum(len(t) for _, t in L))
    json.dump(meta, open(f'{R}/v33m-paginas.json', 'w'), ensure_ascii=False, indent=1)
    ch = [[[[[c, renglones(t)] for c, t in fr] for fr in par] for par in esc] for esc in CHARLAS]
    json.dump(ch, open(f'{R}/v33m-charlas.json', 'w'), ensure_ascii=False, indent=1)
    print('charlas', sum(len(e) for e in CHARLAS) * 2)
