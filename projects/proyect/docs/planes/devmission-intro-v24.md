# Dev Mission: intro nueva, selección con habilidades, escenarios y diálogo (v24)

Estado: **fases A, B y C construidas (v24a, v24b) y D provisional (v24c), E (v24d) y F (v24e)**, sin jugar (25/11/2026). Base de v24e: v24d (`518d1f3c…`).

## Pedido de Leon (25/11/2026)

"pasemos ahora a la intro, la mejoraremos, conservaremos la original pero pasaremos a esto":

1. Pantalla negra desde el inicio; sobre el negro aparece el logo con fundido y luego se oculta con fundido.
2. Después aparece, también con fundido, la selección de héroe.
3. En la zona del retrato del héroe se usan los retratos de los personajes de D.O.N (hoy sólo el Tauren y Cairne
   tienen retrato).
4. Debajo del retrato van los iconos de las habilidades; al hacer clic en uno, el cuadro de abajo dice lo que hace.
5. La selección de jefe pasa a ser **selección de escenario**: en lugar del círculo, un cuadrado (rectangular) con
   4 capturas del terreno desde distintas vistas. Los efectos de cambio, hoy circulares, pasan a forma rectangular.
   Hay 3 escenarios.
6. Después va directo a la presentación del jefe (sigue Nereus) y de ahí al mapa.
7. Diálogo entre dos personajes con la maqueta de conversación de UI Studio: los peruanos poseyeron a los residentes y
   quieren entrar al grupo; no los dejes y derrótalos. Diálogo más extenso para que luzca y dé sentido a las voces.

## Estado actual (v23o, comprobado en el j)

- Inicio: 3 s de negro, `Intro_Begin` → `Intro_Show` (modelo de intro `Intro_U` 'uidi' con IntroCancion.mp3, 12,5 s) →
  `Intro_End` → `Title_Begin` (fondo, logo nebulosa `DT0C`, botón Start y gemas de jugadores) → `Mode_Start`
  (pantalla de modos) → `Hero_Begin` (selección, 9 celdas: Tauren, Cairne, Goku, Freezer, Trunks, Naruto sabio,
  Naruto Kurama, Vegeta, Vegito) → `Boss_Start` (ruleta circular de jefes, `Boss_Build`/`Boss_Fly`) → `Pres_*`
  (presentación VS) → `Title_Exit` → partida.
- Panel del retrato: `Hero_Bg[3..5]` en x 1487 (marco `DT3E`); retratos sólo `Hero_Portrait` (Tauren) y `Hero_Cairne`;
  `Hero_ShowPortrait` los escala localmente (GetLocalPlayer, sólo visual). Las celdas de D.O.N no tienen retrato ni voz.
- Escenarios: los tres terrenos están en el mapa (Swamped Temple, la ciudad de pattack, Gold Port), pero la partida
  sólo usa Gold Port desde v23i: puntos de oleada (`DevWave_Marcadores`), tienda (`DevTienda_Datos`), munición
  (`Recarga_*`), límites (`Arena_Camara`) y cámara del héroe están escritos para Gold Port. Los datos de Swamped y de
  la ciudad existen en versiones anteriores (v22w y antes; v22x-v23h) y en `puntos/guardado-*`.
- Conversación: `ConversationUI` y `DialogueData` (del sistema TerrainDev/dialogue-system) ya están dentro del mapa,
  sin uso en la partida. Pool fijo de 14 texttags, 2 retratos, 3 renglones × 4 fragmentos, Esc/derecha avanza.

## Fases propuestas

Cada fase es una versión entregable (v24a, v24b…), con su variante -prueba; la anterior no se reescribe.

| Fase | Entregable | Archivos/objetos |
|---|---|---|
| A | Negro → logo con fundido de entrada y salida → selección con fundido. La intro vieja se conserva en el código (constante o variante). | j: `Intro_*`, `Title_Begin`, `Title_Black`; logo existente `DT0C` u otro que dé Leon |
| B | Retratos de D.O.N en el panel: un retrato por celda 2-8, escalado local como los actuales. | modelos/retratos de D.O.N ya importados; 'uidb'/retrato por celda; `Hero_ShowPortrait` |
| C | Iconos de habilidades Q W E R bajo el retrato (trackables por jugador); clic → texto en el cuadro de abajo. | iconos BTN de cada kit, tooltips de los objetos; texttags dentro del presupuesto de 100 |
| D | Selección de escenario rectangular: 3 escenarios, 4 capturas cada uno, efectos de cambio rectangulares. Elección → la partida carga los datos de ese escenario. | texturas BLP ≤ 512 de las capturas; `Boss_*` reescrito como `Esc_*`; datos por escenario (oleada, tienda, munición, límites, cámara) |
| E | Tras el escenario, presentación de Nereus (sin ruleta) y entrada al mapa. | `Pres_*`, `Boss_Decide` |
| F | Diálogo de dos personajes al llegar al mapa, con la historia de los peruanos; las oleadas esperan a que acabe. | `ConversationUI`, `DialogueData` regenerado con `tools/story.mjs` (sin tocar el mapa ni el build.py de dialogue-system) |

Orden: A → B → C → E → D → F. La D es la más grande: necesita las capturas y devolver a Swamped y a la ciudad sus
datos de partida (las razas de v23j se hicieron para Gold Port; comprobar que sirven en los otros dos).

## Riesgos y comprobaciones

- Presupuesto de texttags (100) con el texto de habilidades y el diálogo (14 propios) a la vez que el HUD.
- Trackables nuevos no se destruyen: crearlos una vez y ocultar por modelo, como las celdas actuales.
- Lo local (retratos, hover, texto de la habilidad) sólo visual dentro de GetLocalPlayer; la elección de escenario
  es sincronizada (clic de trackable). Al tocar lo local: LAN de dos clientes (memoria `pruebas-segun-local-player`).
- Escenario elegido por varios jugadores: hace falta una regla (voto, el anfitrión, el primero).
- Rendimiento del diálogo: ConversationUI sigue la cámara cada 10 ms.

## Decisiones de Leon (25/11/2026)

- Start (gemas de jugadores) y Modos **se quedan**: logo → Start → Modos → héroe → escenario → Nereus → mapa.
- Capturas de escenario: variante de cámaras que Leon lanza; se capturan con grim y se hacen las texturas.
- Diálogo: **Cairne y el Tauren**. Momento (propuesta, sin confirmar): al llegar al mapa tras Nereus; la oleada 1
  espera a que acabe.
- Intro original: variante aparte (`-intro-original`).

## Hallazgo: los menús no se usaban desde v17c

`Tut_Begin` (llamado por Title_Init) iba siempre a `Tut_Entrar`: entrada directa, héroe fijo por color (v20y/v21d)
salvo que se hubiera elegido. Intro, Start, Modos, selección, ruleta de jefes y presentación siguen en el código pero
no se ejecutaban; la última variante con intro fue v15c-prueba-intro. Desde entonces llegaron los 9 personajes, D.O.N,
Gold Port y el resto: la fase A es también la primera prueba de esa cadena en mucho tiempo.

## Fase A: v24a (25/11/2026)

- `scripts/v24a.py`: Tut_Begin la primera vez llama `Intro_Arrancar` (por nombre); tras el título sigue entrando a la
  partida. Intro nueva (`Intro2_*`): 1 s de negro, logo `DT0C` en el centro con fundido 1,5 s + 2 s + 1,5 s (vértice
  alfa, paso de 0,03 s), IntroCancion, y Title_Begin desde negro. `Intro_Original` (variante) usa la intro de siempre.
- `scripts/hacer-v24a.sh`: j igual en dos pasadas, pJASS, reextracción, sólo cambia war3map.j, `mpq verify`.
  v24a `6d27e3e5…`, v24a-intro-original `4bdfef25…`. **Validated**; sin jugar.
- Comprobar al jugar: fundido del logo, que el Start aparece, Modos, selección (9 celdas), ruleta, presentación y que la
  partida empieza con el héroe elegido.

## Fases B y C: v24b (25/11/2026)

Leon tras v24a: centrar el logo; Start y Modos no salen (se saltan, el código queda); iconos de las técnicas bajo el
retrato; retratos para los personajes nuevos.

- Logo de la intro nueva en py 443 (antes 540). Tras la intro (nueva u original) `Title_Directo`: título armado y
  oculto sin Panel_Begin, humanos inscritos, modo 2 y `Hero_Begin`. Hero_Begin sólo llama Mode_Out si Mode_Built.
- Retratos (`scripts/retrato_fijo_v24b.cjs`, fuentes en `fuentes/v24b/` con SHA256SUMS): pose fija de la secuencia de
  reposo vista por la cámara del modelo, proyectada en el marco de los retratos ligeros, un hueso Billboarded.
  Unidades `dpg2 dpf3 dpt4 dpn5 dpk6 dpv7 dpw8` (`objetos_v24b.py`, copias de 'dta0'). Naruto usa su modelo de
  unidad (su retrato era un plano BTN) y Freezer su modelo con 'Frieza Cam'; a Kurama se le quita el plano de brillo.
- Iconos: uno por técnica (54), 38 px en py 528, orden Q W E R, X T S A, pasivas; 16 trackables de medio hueco
  (`HeroHitHab.mdx`, tipos 150-165). Clic → nombre con tecla y descripción (atp1/aub1 del puente; Afterimage sin
  puente, texto propio) en 9 texttags (nombre + 7 renglones + coste gris). Todo sólo visual (GetLocalPlayer).
- `scripts/hacer-v24b.sh`: modelos y w3u iguales en dos pasadas, j igual en dos pasadas, pJASS, reextracción de j,
  w3u, imp y los 8 modelos, sólo cambian j/imp/w3u y entran 8 imports, `mpq verify`.
  v24b `14d6a6e2…`, v24b-intro-original `a6bf82c3…`. **Validated**; sin jugar.
- Comprobar al jugar: logo centrado; tras el logo va directo a la selección (sin Start ni Modos); retrato de cada
  personaje de D.O.N en el marco y su encuadre (Freezer tiene un brazo cruzado); iconos bajo el retrato, clic y texto
  (ancho de 40 caracteres dentro del cuadro); la ruleta y la presentación siguen; varios jugadores: LAN.

## Fase D provisional y mutaciones: v24c (25/11/2026)

Leon tras v24b: la selección de jefe pasa a ser de escenario con los disponibles; nerf de la curación enemiga; el resto
de mejoras de enemigos al 50 % en comunes y al 25 % en élites y jefe. Respuestas: curación a un cuarto, los tres
escenarios jugables, iconos provisionales sin capturas.

- `scripts/v24c.py`, Mut_Aparece: lo sumado de vida, daño, carrera, armadura y ataque ×0,5 (comunes) o ×0,25 (élites y
  jefe), antes de la doble vida de los comunes; regeneración ×0,25 en todos. Corona del jefe (mejoras y daño) y
  Élite feroz ×0,25 (mínimo una); Espinas 2 % por nivel (antes 8 %). Sin tocar las que cambian cuántas unidades salen
  (Escolta, Promoción, Horda, Pocos pero fuertes, Estallido, élites extra, ritmo de salida). 31 textos al nivel 3.
- Escenarios: `Esc_Elegido` (0 Swamped, 1 ciudad, 2 Gold Port, por defecto 2) y `Esc_Datos`. `DevTienda_Datos` y
  `DevWave_Marcadores` despachan a las copias de v22w (Swamped), v23h (ciudad) y v24b (Gold Port); Title_Partida
  recarga los puntos, rehace Arena_Camara y pone la cámara en el inicio; Game_Enter usa inicio y visión del escenario;
  tienda y munición con el número de puntos de cada uno (10/10/20 y 20/26/15).
- Pantalla: la ruleta de jefes con 3 celdas (iconos `DX00-DX02` en el w3b: BTNTempleOfTides, BTNTownHall,
  BTNHumanShipyard), nombre del escenario en el centro, sin esferas; título "Selección de escenario". La votación
  (y el bot) eligen escenario; el tablero de estrategia y la presentación siguen con Nereus.
- `scripts/hacer-v24c.sh`: w3b y j iguales en dos pasadas, pJASS, reextracción, sólo cambian j y w3b, `mpq verify`.
  v24c `2fb50c62…`, v24c-intro-original `3a2f1817…`. **Validated**; sin jugar.
- Comprobar al jugar: las tres celdas y sus nombres; que entra al escenario votado; oleadas, tienda, munición,
  cámara y minimapa en Swamped y la ciudad (sus datos son de v22w/v23h, antes de razas, artillería y voces); dureza
  de las mutaciones.

## Fase E y vista previa: v24d (25/11/2026)

Leon tras v24c: al hacer clic en un escenario no cambian icono ni nombre hasta pulsar Lock in; sin modo estrategia,
directo a la presentación del jefe.

- `scripts/v24d.py`: tres cuadros `Esc_Prev` con el icono de cada escenario; `Esc_Previa` (tras cada clic de celda)
  muestra a cada jugador el de su celda y su nombre, sólo visual (escalas y texttag ya existentes). Lock in sólo suena;
  al acabar el tiempo se ocultan las previas y el ganador sale para todos (Boss_Display).
- Tras salir volando las celdas (Strat_Fly) `Esc_SinTablero` oculta las piezas de la selección y llama `Pres_Begin`;
  el tablero de estrategia no aparece.
- `scripts/hacer-v24d.sh`: sólo cambia war3map.j. v24d `518d1f3c…`, v24d-intro-original `756ff703…`. **Validated**;
  sin jugar. Toca lo local (vista previa): con varios jugadores, LAN.

## Fase F: diálogo Cairne-Tauren, v24e (25/11/2026)

- Guion de 14 mensajes (Tauren a la derecha, Cairne a la izquierda): la gente del lugar está poseída por espíritus
  que piden unirse al grupo; quien los acepta les abre la puerta a otro cuerpo; no se les deja entrar; las voces al
  derribarlos son el espíritu que pierde su refugio; al final llega el que los guía. Fuente:
  `scripts/dialogo_v24e/v24e.json` (y `guion_v24e.py`).
- Generado con `dialogue-system/tools/story.mjs` desde una copia en el scratchpad (el original no se toca): 14
  páginas, 1284 prefijos, 14 texttags. El validador de UI Studio sólo admite paladin/tauren: se genera con paladin y
  `v24e.py` cambia el lado izquierdo a Cairne ('dca0', reposo 0 de 12 s, habla 1).
- `scripts/v24e.py`: DialogueData en JASS plano (27 bloques con ExecuteFunc); `ConversationUI___Start` ya no lanza
  las oleadas: abre el diálogo a 1,5 s y `Dlg_Fin` (al cerrarse) destruye sus 14 textos y retratos y arranca
  `DevWave_Arrancar` 3 s después. Corrige un fallo heredado: el bucle de renglones empezaba en 8 y sólo creaba 4 de
  12. ESC o flecha derecha pasan el diálogo, cualquier jugador; `Shop_Esc` no actúa mientras está abierto.
- `scripts/hacer-v24e.sh`: sólo cambia war3map.j. v24e `5d339433…`, v24e-intro-original `a9a9dc9c…`.
  **Validated** (pJASS, reextracción, mpq verify, copia en WOE); sin jugar.
- No comprobado: encuadre del retrato de Cairne en el marco (nunca se usó en el diálogo), lectura del texto en
  pantalla, y multijugador: el marco y el texto siguen la cámara del primer jugador; los demás no lo verán bien.

## Próximo paso

Leon juega v24e. Siguen las capturas de los escenarios (variante de cámaras que lanza Leon) para completar D.
