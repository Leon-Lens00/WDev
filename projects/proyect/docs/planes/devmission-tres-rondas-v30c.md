# Dev Mission v30c: 3 waves por mapa, tienda entre mapas y entrada con teletransporte

Base: v30b-motor (45573334…). Estado: **v30c y v30d construidos y Validated** (pJASS, dos pasadas, reextracción, bytes-diff, verify); **sin jugar**.
Parejas aceptadas por Leon («queda perfecto»).

## Pedido de Leon (03/12/2026)

- 3 waves por mapa, sobre la versión motor. El flujo sigue igual: el jefe sale a la mitad de las bajas.
- Proponer qué par de jefes se queda por wave: se retiran 4 jefes por mapa.
- VP: una wave por tramo.
- Ocultar el indicador de la tienda.
- Al terminar la oleada y los resultados del mapa:
  1. Fundido a negro. Al aclarar, la cámara ya está en la tienda.
  2. Sin salida con Esc. El jugador elige las mejoras y ve las ganadas.
  3. Con «Entendido» pasa al menú de la tienda, con 45 s de compra.
  4. Al acabar el tiempo, fundido y aparición en el siguiente mapa con otro fundido.
- Durante el diálogo, las unidades de los jugadores están ocultas y quietas. Tras el READY aparecen con el efecto de
  teletransporte de entrada y salida de los enemigos, en cada escenario.

## Estado actual (v30b, Rush)

- 5 waves por mapa. La wave w trae los jefes k = 2w−2 (A) y 2w−1 (B) de la raza (`Ola_W`).
- La vida de los jefes usa la tanda w+5 (`Jefe_TandaV`).
- `zj` r k: 10 jefes por raza (k 0..9). La vida base sube con k, de 11.226 a 12.904.
- VP cambia de tramo según los jefes salidos (`JefePres_Ronda` ≥ 4 y ≥ 7).

## Parejas propuestas (A + B por wave; k entre paréntesis)

| Mapa (raza) | Wave 1 | Wave 2 | Wave 3 | Retirados |
|---|---|---|---|---|
| Swamped Temple (nagas) | Atracador mur'gul (1) + Lanzasombras mur'gul (2) | Mirmidón naga (4) + Serpiente alada (6) | Tortuga dragón (8) + Guardia real naga (9) | Esclavo mur'gul, Bruja del mar, Dragón mordedor, Invocadora |
| La Ciudadela (peruanos) | Peruano Obrero (1) + Peruana Sidosa (5) | Peruano Tanque (3) + Matias (7) | Maxmaso (8) + Peruano de la Montaña (9) | El Caníbal, Warlock, Negromancer, Black Spider |
| Gold Port (humanos) | Soldado raso (1) + Fusilero (2) | Hechicera (4) + Caballero (7) | Jinete de grifo (8) + Motor de asedio (9) | Campesino, Sacerdote, Mortero, Deshacedor |
| Village Protectors (demonios) | Fel Stalker (1) + Felguard (3) | Fallen Witch (4) + Queen of Suffering (6) | Demonio guardián (7) + Vulcanus (9) | Flesh Golem, Ice Spectrum, Reina nerubiana, Infernal Stalker |
| Costa del Caribe (elfos de la noche) | Cazadora (1) + Dríade (2) | Druida de la Garra (4) + Jinete de hipogrifo (6) | Quimera (8) + Gigante de la montaña (9) | Arquera, Druida de la Zarpa, Dragón feérico, Arrojador de gujas |
| Base militar (no-muertos) | Necrófago (1) + Demonio de la cripta (2) | Banshee (4) + Gárgola (5) | Abominación (8) + Wyrm de escarcha (9) | Acólito, Nigromante, Carro de despojos, Estatua |
| Campo de Yetix (pingüinos) | Comandante Aleta (1) + Sargento Pico (2) | Chamán de la Roca (4) + As del Hielo (5) | Pingüino Emperador (8) + Yetix (9) | Gran pingüino, Madre Araña, Gordo Bigotes, Capataz Mayor |
| Selva Zandalari (orcos + dinos) | Arrancacabezas (2) + Lomo de Vela (3) | Curandero (4) + Cuerno Roto (5) | Kodo (8) + Rey Tirano (9) | Raptor negro, Grunt, Espíritu caminante, Suchomimus |
| Templo Zandalari (elfos de sangre + dinos) | Arquera alta elfa (2) + Cabeza de Piedra (1) | Mago de sangre (5) + Cuerno Sangriento (3) | Kael'thas (8) + Gran Espinosaurio (9) | Raptor del templo, Deshacedor, Guardabosques, Alosaurio |

Criterios:
- de menos a más fuerte;
- mezclar cuerpo a cuerpo, distancia y aire;
- el jefe emblemático al final;
- en Zandalari, un orco o elfo con un dino;
- fuera los que repiten modelo (pingüino grande ×3) o no son de la raza.

## Dudas abiertas

1. Entre las waves de un mismo mapa, ¿no hay tienda (golem) y la siguiente wave empieza tras los resultados?
2. Vida de los jefes: ¿tandas 6, 8 y 10 (el último igual de fuerte que ahora) o 6, 7 y 8?
3. «Indicador de tienda»: ¿la marca del golem en el mapa o el aviso del HUD?

## Diseño aceptado y entregado

### v30c (`scripts/v30c.py`, `hacer-v30c.sh`, `entrar-v30c.sh`) — `1ba4de1f…`
- 3 waves por mapa en Rush; 6 jefes por mapa con la tabla de arriba (`Jefe_Cod`/`Jefe_K`, puertas 6..1); el B de la
  presentación y la barra sale de `JefePres_NB`.
- Elecciones mías (decirlas a Leon): vida de jefes con tandas 6, 8 y 10 (`2w+4`); tipos de comunes 4, 7 y 10
  (`3w+1`); en la wave 3, las mejoras antes del cuadro de resultados. Cajas de munición ceil(N·w/3).
- Fin de wave 1 y 2: muertos los dos jefes, espera a que no quede enemigo (sondeo 0,5 s; 12 s sin nadie en el mapa
  como respaldo) y 4 mejoras (RefP_Jug: 2 de Armas y 2 técnicas) en una fila que baja con «Ganaste 4 mejoras», 8 s.
- VP: el tramo cambia tras las waves 1 y 2 (`Tramo_Ya`).
- Fin de mapa: fundido, «Tus mejoras» sin Esc ni compra, Entendido → pantalla de listos (8 cuadros en 2 filas con
  retrato, nombre y Listo/Esperando, «?» en huecos), 45 s / 3 s si todos listos / listo automático y 3 s; fundido al
  mapa siguiente.
- Indicador de la tienda oculto. Héroes ocultos y en pausa en el diálogo de llegada; aparecen con MassTeleport al READY.
- Segundo tema de música con la presentación de los jefes de la wave 2.

### v30d (`scripts/v30d.py`, `charla_v30d.py`, `hacer-v30d.sh`, `entrar-v30d.sh`) — `f2de283f…`
- Charla tras cada pareja de jefes (Leon, 03/12): cuadro blanco 'DCH0' 540×170 abajo a la derecha con el hueco negro
  del retrato, entra desde la derecha; nombre arriba, texto a la derecha que se escribe (30 letras/s, tecleo del
  diálogo de llegada), voz del personaje al empezar cada frase, 2,2 s de espera y sigue sola. 3 frases por charla,
  27 charlas (9 mapas × 3 waves) con los 9 personajes; el Soldado lleva la base militar y Yetix su campo.
- Retratos con secuencia de habla: Tauren, Cairne, Ivan, Fénix e Invoker; Soldado, Lob, Yetix y Shinigami se mecen.
- Soldado: voces de selección del Capitán (antes Fusilero).

### v30e (`scripts/v30e.py`, `charla_v30e.py`, `hacer-v30e.sh`, `entrar-v30e.sh`) — `dc1d9a34…`
Ajustes de Leon tras jugar v30d (capturas 03/12):
- Fila de «Ganaste 4 mejoras» más al centro: cada 400 desde X 360 (antes cada 436 desde 306).
- Cuadro de charla: ya no es el dibujo de referencia; se recorta FrameOpenBlue.blp (panel del diálogo de llegada):
  bloque del retrato a la izquierda y panel de rejilla a la derecha. Nombre dentro del panel, texto claro, retrato a
  108 px en el hueco de 120.
- Selección de héroe: nombre del héroe en Y 258 (pisaba el borde del marco) y «Modo de Juego» en Y 216, en el hueco
  bajo «Tiempo de selección» (estaba encima del reloj).

### v30f (`scripts/v30f.py`, `hacer-v30f.sh`, `entrar-v30f.sh`) — `90338ed4…`
Leon tras jugar v30e («se ve bien»):
- Barras de vida de los héroes ocultas mientras se ven las 4 mejoras (`Ola_PremioOn`); vuelven al empezar la wave.
- Charla: los retratos sin habla (Soldado, Lob, Yetix, Shinigami) quedan quietos (antes se mecían).
- Charla: espera tras escribir 3 s + 1 s cada 60 letras (antes 2,2 s).

### v30g (`scripts/v30g.py`, `dialogo_v30g/guion_v30g.py`, `hacer-v30g.sh`, `entrar-v30g.sh`) — `f1dd519e…`
Rework de los diálogos de llegada (pedido 03/12) con los 9 personajes y la misma historia de v26m/v26n:
- Protagonistas: pantano Cairne/Tauren (Lob, Ivan, Yetix poco); ciudadela Soldado, Invoker, Shinigami; Gold Port
  Soldado; aldea Fénix (Shinigami, Invoker); Caribe Soldado, Yetix, Ivan, Invoker; base militar Soldado (Shinigami,
  Yetix); campo de Yetix Yetix (Soldado, Lob, Fénix); selva Lob (Shinigami, Invoker); templo Ivan (Fénix, Invoker);
  epílogo todos. El Yetix jefe es una copia de natilla del Yetix aliado (como en la charla de v30d).
- Los bloques sin uso (epílogos viejos: juego 1 páginas 56-69, juego 2 28-41) quedan con «...».
- Por página: nombre y color de texto de quien habla; retrato de cada lado por celda (9 retratos por lado, Dlg_Retratos
  al empezar la página); habla con la secuencia de habla del retrato (Tauren 4, Cairne/Ivan/Fénix/Invoker 1), los
  demás quietos; voz de cada personaje en su primera frase de la conversación y en la última frase.
- Cairne siempre a la izquierda y Tauren a la derecha; los demás al lado contrario de quien habló antes.
- Sin comprobar en juego: encaje de los retratos nuevos en las ventanas del panel (misma escala y profundidad que
  Cairne/Tauren; los de pared, celdas 5-8, usan 418 en la selección) y el cambio de retrato entre páginas.

### Pendiente
- Misiones por wave y misión principal por mapa: propuesta en `devmission-misiones-v30h.md`.
- Sin comprobar en juego: encuadre de los retratos con la cámara de partida (creados mirando a 270 como los del
  diálogo de llegada), legibilidad del texto sobre blanco, pantalla de listos y textos locales (conviene LAN de 2).
