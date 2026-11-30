# Dev Mission: Gold Port y waves por raza

Estado: **v23j con waves por raza en Gold Port** (24/11/2026); ver la sección v23j.

## Objetivo

Leon, 23-24/11/2026: "Prepara grupos wave de unidades y trae ese terreno, nuestro grupo de wave será nivel de razas,
así que crearemos wave humanos, elfos de la noche, muertos, orcos, elfos sanguinarios. Debe estar junto a presentación
de jefe, iconos en barra de vida y demás que aclaremos luego".

Aceptación: jugar en Gold Port una partida de 10 waves de una raza, con élites y jefes de esa raza, presentación del jefe,
icono en la barra y nombre, sin cambiar Swamped ni la ciudad de pattack.

## Decisiones de Leon (24/11/2026)

- **Raza:** una raza para toda la partida: las 10 waves con unidades de esa raza (p. ej. humanos).
- **Arena:** Gold Port es la predeterminada; Swamped y la ciudad siguen en el mapa para elegirlas más adelante.
- **Tiles:** liberar los 2 menos usados para que Gold Port conserve su aspecto.
- **Jefe:** una unidad grande de la raza (la versión gigante del tipo nuevo de la ronda, como ahora), no un héroe.
- Pendiente de aclarar: cómo se elige la raza (propuesta: sorteo por partida hasta que exista el menú, con `-raza N`
  en la variante de prueba) y lo demás que Leon indique al terminar el terreno.

## Fuente

- `~/Descargas/(2)GoldPort2.8.2.w3x` (sólo lectura), SHA-256 `8e1d6aa5…`; copia en
  `work/titulo-devmission-20261026/fuentes/goldport/`, extraído en `fuentes/goldport/x/`.
- Melee 1v1 de Anomines/Kai Trausenegger, guardado con el editor 1.31.1 (w3i versión 28). Terreno, doodads y unidades
  en formato clásico (w3e 11, doo 8/11). Los 60 tipos de doodad existen en 1.27b.
- 128 × 96 casillas, Cityscape (Y) con suelos de Sunken Ruins; mucho agua (puerto), 180 vértices de rampa, capas 3-7.
- Script: sólo melee. No se copia nada del script ni sus 135 unidades (minas y creeps).

## Fase 1: terreno (hecha, falta el guardado de Leon)

`scripts/goldport_pegar.py` sobre el terreno de v23h y el w3i de `puntos/guardado-ciudad-1048`:

- Mapa de 224 × 272 a **352 × 272** casillas, ampliado sólo al este. El origen no cambia: Swamped, la ciudad, menús y
  doodads especiales conservan sus coordenadas.
- Gold Port con +21504 en X y +18688 en Y. Zona jugable: X 14336..28416, Y 12672..24320 (a la altura de la ciudad).
- Tiles: Ztil (123 vértices) y Zbkl (182) pasan a Zbks; sus huecos los usan Yhdg (césped de Gold Port) y Yrtl.
- Cliffs: los del bioma actual (CYsq → CZlb), como en la ciudad.
- Agua, rampas, capas y borde negro de Gold Port, conservados. Las columnas nuevas fuera de Gold Port son borde sin paso.
- Pathing y sombras por casilla; lo no jugable de Gold Port, sin paso.
- 1726 doodads añadidos. w3i: márgenes 15/10/15/10, área jugable 327 × 247.
- Copia para el editor: `puntos/GoldPort-Puntos.w3x` (`9e72e45f…`), base el guardado de Leon `9fc7c547…` con sus
  marcadores. Reextracción por hash de w3e, wpm, shd, doo y w3i; `mpq verify` correcto. Vista:
  `puntos/GoldPort-Puntos-vista.png`.
- Pendiente: que Leon abra la copia, coloque en Gold Port los puntos `nPto` (oleadas), `nPtA` (tienda) y `nPtB`
  (munición), y la guarde. Comprobar en el juego que 1.27b carga 352 × 272 (272 de alto ya cargó en v22x).
- Al guardar, el editor recalcula el borde negro sólo con los márgenes del w3i (pasó con la ciudad): el terreno de juego
  sale de `goldport_pegar.py`; del guardado sólo se toman los puntos.

## Fase 2: unidades por raza (propuesta, por confirmar)

10 tipos por raza en orden de ronda; cada tipo tiene común, élite (`ne`) y jefe gigante (rondas 2-10), como ahora.

| Ronda | Humanos | Elfos de la noche | No-muertos | Orcos |
|---|---|---|---|---|
| 1 | hpea Campesino | earc Arquera | uaco Acólito | opeo Peón |
| 2 | hfoo Soldado | esen Cazadora | ugho Necrófago | ogru Grunt |
| 3 | hrif Fusilero | edry Dríade | ucry Demonio de la cripta | ohun Arrancacabezas |
| 4 | hmpr Sacerdote | edoc Druida de la Zarpa | unec Nigromante | oshm Chamán |
| 5 | hsor Hechicera | edot Druida de la Garra | uban Banshee | odoc Curandero |
| 6 | hmtm Mortero | efdr Dragón feérico | ugar Gárgola | orai Incursor |
| 7 | hspt Deshacedor | ehpr Jinete de hipogrifo | umtw Carro de despojos | ospw Espíritu caminante |
| 8 | hkni Caballero | ebal Arrojador de gujas | uobs Estatua de obsidiana | owyv Jinete de viento |
| 9 | hgry Jinete de grifo | echm Quimera | uabo Abominación | okod Kodo |
| 10 | hmtt Motor de asedio | emtg Gigante de la montaña | ufro Wyrm de escarcha | otau Tauren |

- **Elfos sanguinarios:** 1.27b sólo trae unas 6 unidades con su aspecto: nbee ingeniero, nbel teniente, nhem/nhef
  alto elfo, hspt deshacedor, hdhw dragonhawk (más los héroes Mago de sangre y Kael). Faltan unos 4 tipos: completar con
  modelos de héroe sin brillo (como Matias), con modelos que pase Leon o con otra decisión suya.
- Objetos nuevos: 29 por raza (10 comunes, 10 élites, 9 jefes) = 145; los de pattack siguen para la ciudad.
- Código: las comprobaciones por rangos de rawcode (`ne00..ne09`, `nj02..nj0A`, `Mut_Comun`, `DevFuego_Tipo`,
  `DevJefe_Tipo`, `Sup_Base`, textos de mutaciones con nombres de enemigos) pasan a tablas por raza.
- Voladores (grifo, gárgola, wyrm, hipogrifo, quimera, dragón feérico, jinete de viento): cruzan el agua del puerto;
  revisar la IA de WaveAI y los puntos.

## Fase 3: presentación del jefe y barra

Por cada jefe nuevo (45): PresJefe (modelo girado y encajado, método v23d/v23e), JefeIcono (BTN del juego) y JefeNombre
en imagen. Pesa unos 135 BLP: medir el tamaño del mapa.

## Fase 4: arena en el juego

Puntos de Gold Port por arena, `Arena_Camara` 1,5:1 para Gold Port, `Camera_DummyUnit` dentro de la arena,
`bj_mapInitialPlayableArea` que la cubra (lección del Tauren), visión, tienda y munición. Variante `-prueba` con
registros de arena, raza, waves y rawcodes creados.

## v23i: Gold Port como arena (24/11/2026)

Leon: listas por raza "se ven bien" y "ya agregue los puntos". Guardado `puntos/guardado-goldport-1532/`
(`GoldPort-Puntos.w3x`, `ee86efce…`): en Gold Port 57 `nPto`, 20 `nPtA` con 20 `hpea`, 15 `nPtB`. En Gold Port no
cambió el terreno; el editor volvió a añadir Zbkl a la lista de tiles (17), por eso el terreno de juego sale siempre de
`goldport_pegar.py`.

- `scripts/v23i.py`: 57 puntos de oleada; tienda entre 20 puntos; 15 zonas de munición; inicio en (21344, 18464), libre a
  256; `Arena_Camara` X 13504..29248, Y 13312..23808 (1,5:1); visión en la zona jugable de Gold Port;
  `bj_mapInitialPlayableArea` hasta X 28416, Y 24320.
- `scripts/hacer-v23i.sh`: terreno de v23h + Gold Port (w3e, wpm, shd, doo, w3i), j; reextracción por hash; sólo cambian
  esos 6 y attributes/listfile; `mpq verify` correcto.
- v23i `2498f829…`, v23i-prueba `74e663f6…`. **Validated**; sin jugar. Enemigos todavía los de pattack.
- Por mirar en la primera partida: que 1.27b cargue 352 de ancho, inicio, cámara y minimapa en Gold Port, oleadas desde
  sus puntos, tienda y munición, enemigos que crucen o no el agua.

## v23j: waves por raza (24/11/2026)

Leon, tras v23i: "sale bien, continua con las razas".

- **Raza:** sorteo en `main` (`Raza = GetRandomInt(0, 4)`): 0 humanos, 1 elfos de la noche, 2 no-muertos, 3 orcos,
  4 elfos sanguinarios. En `-prueba`, `-raza N` la cambia desde la oleada siguiente.
- **Elfos sanguinarios:** nhef Alta elfa, nbee Ingeniero, nhea Arquera alta elfa, nbel Teniente, hspt Deshacedor de
  hechizos, Hblm Mago de sangre, Hvwd Guardabosques (Sylvanas), hdhw Jinete de dragonhawk, Hkal Kael'thas, hphx Fénix.
  Los tres héroes van como unidades normales con el brillo de héroe quitado (modelo y retrato en `war3mapImported`).
- `scripts/objetos_v23j.py`: 145 unidades (`zc`/`ze`/`zj` + raza + tipo), cada una copia de su ranura de pattack (vida,
  daño, armadura, velocidad, colisión, color de élite, mejora de vida del jefe) con modelo, nombre, icono, sonidos,
  sombra, golpe, proyectil y alcance del tipo de la raza. Élites × 1,6; jefes a 858 de tamaño. Más 135 unidades de
  presentación, barra e icono (`yp`/`yk`/`yi`) y 45 nombres (`YN`, w3b).
- Voladores (grifo, hipogrifo, gárgola, wyrm, jinete de viento, dragón feérico, quimera, dragonhawk, fénix) van por tierra
  como el resto (misma IA, mismas balas); se puede cambiar.
- `scripts/jefe_pres_v23j.py`: 45 presentaciones, iconos de barra y nombres (`v23j/medidas-jefes-v23j.json`).
- `scripts/v23j.py`: tipos por raza; rangos de rawcode por `RazaE_K`/`RazaJ_K`; perfil de distancia por raza (alcance
  ≥ 300), también para Lluvia de flechas; Red de pesca con el plural del tipo 4 de la raza; IA, barras y círculo de
  impacto de los tipos nuevos; presentación, barra y nombre por raza. La prueba anota raza, ronda y tipos en
  `lat\v23j-bolsas.txt`.
- Mapa +16 MB aprox. (45 × 4 recursos del jefe).
- `scripts/hacer-v23j.sh`: objetos y recursos dos veces con el mismo resultado; pJASS correcto; reextracción por hash de
  j, w3u, w3b, imp y los 186 archivos nuevos; sólo cambian esos 4 más attributes/listfile; `mpq verify` correcto.
- v23j `3e27b92a…` (68 MB), v23j-prueba `d20002de…`. **Validated**; sin jugar.
- Pendiente de jugar: las cinco razas, voladores por tierra, encuadre de las presentaciones, iconos y nombres.

## v23k: voces de los peruchos (24/11/2026)

Leon: "recorta los silencios y aumenta el volumen de los sonidos muy bajos para que estén nivelados todos y las
agregaras al juego, sonaran en aleatorio al matar una unidad wave, sin interponerse uno entre otros".

- Fuente: `~/Descargas/Audio de peruchos` (47 notas de voz, sólo lectura), copia en `fuentes/peruchos` con SHA256SUMS.
- `scripts/peruchos_v23k.py`: 2 duplicados fuera (45 voces); silencio del principio y del final fuera y huecos internos
  de más de 0,6 s acortados a 0,3 s (220 s → 195 s); todas a −16 LUFS (±0,5) con limitador a −1,5 dB; MP3 mono 44,1 kHz
  96 kbps (2,4 MB). Escuchables en `v23k/voces/`; datos en `v23k/peruchos-v23k.json`.
- `scripts/v23k.py`: al morir de verdad una unidad de oleada, si no suena ninguna voz, suena una al azar (nunca la misma
  dos seguidas), en 2D para todos a volumen 120; la siguiente sólo tras su duración + 0,3 s. Precarga a volumen 0 con
  las voces de racha. La prueba anota cada voz en `lat\v23k-bolsas.txt`.
- No se coordina con las voces de racha del anunciador: pueden coincidir con ellas.
- v23k `082f3ecf…`, v23k-prueba `9dcd782f…`. **Validated** (pJASS, reextracción por hash, sólo cambian j e imp y 45
  voces nuevas, `mpq verify`); sin jugar.

## v23l: volumen, artillería, resultado de Mutación Evo y vida sobre la base (24/11/2026)

Leon tras jugar v23k: "hace falta subir mas el volumen de los audios, bajar un 10% a la musica y 35% a los rayos"; "los
de rango deben atacar en area tipo el ataque del equipo mortero ... asi el jugador puede esquivar ... como en la wave
peruana"; "mejorar la arquitectura de los resultados ... que muestre lo que es a Boss elite y normales"; "la vida de los
elites baja a 20% de boss"; bonos de vida "en base a la vida base"; "hay musicas que tienen promedio un audio mas altos
que otros"; "los ataques tambien reducir y verificar su amplificacion" (eligió: daño de élite como su vida).

- `scripts/peruchos_v23l.py`: las 45 voces a −11 LUFS (antes −16), limitador a −1 dB; volumen 127 en el j (antes 120).
- `scripts/musica_v23l.py`: los 10 temas de oleada (de −9,11 a −5,50 LUFS) a −8,7 LUFS (±0,2); en el j todos a volumen 58
  (64 × 0,9; antes 48-64 para compensar a ojo). Datos en `v23l/musica-v23l.json`.
- Truenos de la tormenta 95 → 62 (−35 %). El trueno de la presentación del jefe no cambia.
- `scripts/objetos_v23l.py`: los tipos de raza cuyo común tiene alcance ≥ 300 (los 30 de distancia de la IA) atacan con
  artillería como los de la oleada peruana: el proyectil cae donde estaba el blanco al disparar y hace daño en área
  60/100/140 (100/50/25 %); velocidad del proyectil hasta 1100 y arco mínimo 0,15. En v23j se les había puesto
  `missile` (proyectil que persigue). Élites de raza: daño × 0,20 / 0,35 (media). Detalle en `v23l/objetos-v23l.json`.
- `scripts/v23l.py`:
  - Resultado de Mutación Evo: debajo del nombre de cada mutación, en color, a quién afecta (Jefe, Élites y jefe,
    Élites, Comunes, Todos, Toda la oleada, Los de distancia, Cuerpo a cuerpo…).
  - Élites: vida hasta el 20 % del jefe de la ronda (antes 35 %); daño base de élite para los bonos 1,5 → 0,857 × común.
  - Vida: los bonos se calculan sobre la vida base de la unidad (la de al salir, con jugadores y vida de élite;
    `Bono_Base`) y se suman. Antes Super élite multiplicaba la vida y la Mutación Evo sumaba sobre esa vida ya
    multiplicada, y los comunes recibían las mutaciones sobre la vida doble (2 f + 1 → f + 1). El daño ya se sumaba
    sobre el daño base del tipo: sin cambio.
  - Prueba: cada élite y jefe anota vida base y final en `lat\v23l-bolsas.txt`.
- `scripts/hacer-v23l.sh`: audio y objetos dos veces con el mismo resultado; pJASS correcto; reextracción por hash de j,
  w3u, 45 voces y 10 temas; sólo cambian esos 57 más attributes/listfile; `mpq verify` correcto.
- v23l `39c4108c…`, v23l-prueba `8cba48d8…`. **No carga**: el juego se cierra con "Memoria insuficiente" en
  `CustomObjectField` (textos del w3u con un cero de más en objetos_v23l.py). Informe
  `informes/errores/resueltos/2026-11-24-171651-v23l-w3u-no-carga.md`. No usar.
- v23m (corrección, mismo contenido; `scripts/hacer-v23m.sh`, `v23m.py`, registros `lat\v23m-*`): objetos_v23l.py
  corregido y con control de ceros en los textos. v23m `06bee0a3…`, v23m-prueba `08c82ce0…`. **Validated** (incluido el
  control del w3u); carga: Leon la jugó unos 5 min sin cierre; contenido sin evaluar.
- Pendiente de jugar: volumen de voces y música, truenos, que se puedan esquivar los ataques a distancia, el texto del
  resultado y la vida de élites y jefes (registro de la prueba).

- Leon jugó v23m: "fue bien".

## v23n (25/11/2026): voces al azar, en la última muerte y con su texto

- Leon: la voz "debe ser en aleatorio, no siempre al matar, pero si siempre sonar al matar al ultimo enemigos para
  entrar al descanso", y la unidad que la activa suelta un texttag con lo que dice, que sube y desaparece.
- Textos: transcripción automática (faster-whisper small en `work/whisper-env`, venv aparte; `scripts/transcribir_v23n.py`,
  salida `v23n-transcripcion.json`) retocada a mano en `fuentes/peruchos/textos-v23n.txt`. **Leon debe corregirlos**.
- `scripts/v23n.py` (sólo el j): Peru_Muere guarda dónde muere cada unidad de oleada y suena con 20 % (Peru_PROB) si no
  hay otra voz; Ronda_AlTerminar (un tick después de la última muerte) llama Peru_Final, que suena siempre y corta la
  que estuviera. Peru_Sonar crea un texttag (0,020, renglones de ~38 caracteres, color crema) a 110 sobre ese punto, que
  sube y se desvanece con la voz; uno a la vez. Prueba: registro de voces con "azar"/"final" y posición.
- `scripts/hacer-v23n.sh`: j igual en dos pasadas, pJASS correcto, reextracción por hash, sólo cambia war3map.j,
  `mpq verify` correcto. v23n `11195a60…`, v23n-prueba `6fedc2c0…`. **Validated**; sin jugar.

- Leon jugó v23n: "pongamosle 65%". Preguntó si la vida que perdía al golpear al Soldado raso era la Coraza de espinas:
  el común (zc01, Makrura Prawn 'nlpr') no tiene habilidades; lo único que devuelve daño es la mutación Espinas (13),
  sólo en élites y jefe (8 % del golpe por carta, tope 2 % de la vida máxima por golpe y 6 % por segundo). Sin
  registro de esa partida.

## v23o (25/11/2026): voces al 65 %

- `scripts/v23o.py`: Peru_PROB 20 → 65; nada más. `hacer-v23o.sh`: sólo cambia war3map.j, pJASS, reextracción y
  `mpq verify` correctos. v23o `d1bc9779…`, v23o-prueba `6200bd98…`. **Validated**; sin jugar.

## Próximo paso

Leon corrige los textos y juega v23o: frecuencia de las voces, voz final y legibilidad del texto.
