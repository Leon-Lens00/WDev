# Dev Mission: viaje de 13 escenarios (v32u, v32v, v32w)

Plan creado el 06/12/2026 a pedido de Leon («prepara el plan»). Historia y decisiones de detalle en
`devmission-misiones-v30h.md` (secciones v32o-v32t y siguientes); aquí sólo lo necesario para construir.
Objetivo: Warcraft III Classic 1.27b, JASS sin Blz/Frame/Lua. «Construir al final»: cada fase pasa pJASS; el `.w3x`
se arma cuando Leon lo diga. Nada de esto está jugado.

`M` = `/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026`.

## Objetivo y aceptación

Rush/viaje con 13 escenarios en este orden (decisión de Leon, 06/12):

Swamped (0) → Ciudad (1) → Gold Port (2) → VP (3) → **ESD (9)** → Costa (6) → Grom (7) → **Pandaren (10)** →
**Overcraft (11)** → **Altar (12)** → Zona militar (4) → Yetix (5) → **Torre AAA (13, final)**.

Los números 9 a 13 son una propuesta mía. El 8, Templo Zandalari, sigue en el código fuera de la ruta y no se toca.

Se acepta cuando se cumplen las tres condiciones:
- Cada escenario carga con su cámara, su minimapa y su área jugable.
- Las oleadas salen de sus puntos, la tienda y la munición quedan en lo transitable, y el paso al siguiente sigue el
  orden.
- Leon lo juega. Hasta entonces sólo se puede decir **Validated** (pJASS, verify, hashes).

## Bases (identidad)

| Qué | Dónde | Hash |
|---|---|---|
| Script de partida | `M/v32t/war3map.j` (último construido) | ver `M/TerrainDev-Titulo-v32t.w3x` |
| Terreno definitivo | `M/puntos/guardado-viaje-1800/` (guardado de Leon 18:00) | 4b3fee70… |
| Árboles de Altar + puntos de Torre | `M/puntos/Viaje-Puntos-v32u-b.w3x` (`scripts/viaje_b_v32u.py`) | 8d994e1a… |
| Desplazamientos de arenas viejas | `OFF` de `scripts/rehacer_ajuste_v32u.py` | — |
| Generador de la Torre | `docs/planes/aaa-generador-v32u.md` | — |
| Modelos de unidad optimizados | `M/unidades-v32v/` (`scripts/optimizar-unidades-v32v.sh`) | ver abajo |

Originales, todos en sólo lectura:
- Panda Wars y Sanctuary (`~/Documentos/zyx`);
- `TD Dark Citadel v1.6d.w3x`, `Torre - AAA!v1.9fL.w3x`, `Attack of the Brazilians.w3x`;
- `~/Descargas/pattack130.w3x`.

## Decisiones tomadas (Leon, salvo «agente»)

- Orden de 13 de arriba. Torre AAA = Ciudad parte 2 y final: 5 tramos de 2 waves, en el orden Pueblo → Bosque → Hielo
  → Laberinto → Santuario (este orden lo elegí yo; Leon lo dejó a mi elección). Al pasar cada tramo se abre una
  puerta y se activan los nPto/nPtB del siguiente.
- Pandaren: 2 tramos como VP.
  - **Tramo 1 (Panda Wars):** comunes nfrl/nwlt, nfrb/njg1, nfrs/nssp, ntrs/nltl, npn3/nowb, npn2/nhyd, npn1/nlds,
    njga/nowe, nbzw/nbzk, ntrt/nwld.
  - Élites del tramo 1: ShodoPan, Hydra Silver, Furbolg Bone Elder, nfrg, njgb, nowk.
  - Jefes del tramo 1: Npbm, cervecero de tormenta, ntrd, nahy, nbzd.
  - **Tramo 2:** las oleadas originales de Sanctuary (no-muertos, demonios, draenei u000-u00V, que se rehacen como
    tipos propios con base del juego).
- ESD: elfos de la noche, con la misión de defender al Anciano. Overcraft: neutrales, raza 9 (lista en v30h). Altar:
  raza 4, la expedición a Terrallende.
- **Ciudad (1): peruanos + brasileños.** Los 13 brasileños de Attack of the Brazilians usan el mismo Fetish, con sus
  escalas 0,75 / 0,9 / 1 / 2 / 3 / 5, su vida y su velocidad. El renegado usa TrollShaman. Hay 4 voces al matar.
  - Jefes: Negro Cabeza (zj68, Fetish de pattack) y Brazilian (zj69, Fetish azul).
  - La presidenta (persona real) no se trae.
- **Torre AAA:**
  - Comunes, de Dark Citadel: policía PNP y antidisturbios, manifestantes, sicario, Tío Quispe, Paillán, Trollface,
    Macaco; la moneda de oro como bonus.
  - Comunes y élites, de AAA: leopardo, cocodrilo, gnoll pirómano, 3 robots, incinerador, FrikiOgre, araña «waifu».
  - Jefes: los minijefes de Dark Citadel (Faraón, El Turry, Susana Higuchi, Sideral humano/bebasaurio, Pio Chicken,
    Gahela, Chupetín, Pedro Castillo, Aníbal Torres) y el Cuy Mágico.
  - Leon confirmó (06/12) que entran todos, Gahela incluida (yo había recomendado dejarla fuera).
  - Fuera: Emiya, SenSeya y los personajes de franquicia.
- Agente: Sanctuary y la Costa tienen más de 100 nPto. `WAVE_MAX_POINTS` = 100 por tramo, así que se eligen 100
  repartidos (el más lejano de los ya elegidos).

## Fases

### v32u: terreno, puntos y ruta (sin unidades nuevas)

Entregable: `hacer-v32u.sh` → `TerrainDev-Titulo-v32u.w3x` y su `-prueba`.

0. **Arreglo de la pantalla en negro entre mapas** (informe errores/2026-12-06-183418-devmission-pantalla-listos-negro.md):
   `Lst_Abrir` arranca primero su reloj y el fundido de entrada, y monta cada jugador en su propio hilo; `Info_Lineas`
   más barata. Probar con 3-4 jugadores y muchas mejoras hasta pasar del mapa 3. Aprobado por Leon (06/12): «aplicaríamos
   ese arreglo y ver cómo va».
1. **Mapa base.** Terreno, wpm, doo, w3i, shd y mmp del guardado de 18:00. Doodads y tipos propios de Altar
   (Ba00-Ba05 e imports) de v32u-b. Quitar Zbkl (17.º tile sin uso, para dejar 16). w3u/w3a y demás objetos de v32t.
   Imports: los de v32t más los de ajustar7b/8 que use el doo.
2. **Puntos de arenas viejas.** `DevWave_MarcadoresN` y `DevTienda_DatosN`, además de `Esc_CX/CY/SX/SY`, `Esc_Cam`,
   `Esc_Vis`, `Recarga_*` y `Tramo_*` de VP.
   - Desplazarlos con el `OFF` de cada arena, en unidades (casillas × 128).
   - Comprobar cada punto contra el wpm nuevo con `scripts/revisar_puntos_v25y.py`.
3. **Puntos de arenas nuevas.** Funciones `…9` a `…13`, leídas del `war3mapUnits.doo` del guardado (por firma de tipo).
   - Para Pandaren, Torre AAA y la Costa rehecha, un juego por tramo; como mucho 100 nPto por tramo.
   - Torre: los puntos provisionales de v32u-b hasta v32w.
4. **Escenarios 9-13 en `Esc_*`.** Nombre, centro, salida, tienda, recarga, visión y cámara. Hay que añadir ramas a
   cada `if Esc_Elegido == …`.
   - Antes, listar todos los consumidores de `Esc_Elegido`: más de 120 usos, entre ellos 20798, 24453, 26283, 26379 y
     37600 del j de v32t.
   - Cada cadena debe quedar por debajo de unos 90 elseif.
5. **Ruta.** Sustituir el bloque de `Esc_Elegido = …` (j de v32t, unas 68381-68390) por la tabla del orden de arriba.
   Ajustar también:
   - `Esc_Final` (pasa a ser e == 13);
   - el juego de diálogo por escenario (`Dlg_Datos*`).

   Los escenarios nuevos usan, por ahora, el diálogo del grupo más cercano; los textos propios van en otra entrega.
6. **Cámara, minimapa y área jugable.** Cuatro pasos de la skill («Arena nueva o terreno agregado») en cada arena,
   empezando por estas:
   - ESD llega a y 447 y Overcraft a y 445, con el borde en 448: comprobar márgenes.
   - El rect jugable del final de `main` debe ser el del w3i nuevo.
7. **Razas provisionales.** Las 5 arenas nuevas usan, hasta v32v, una raza existente: ESD 5, Pandaren 7, Overcraft 0,
   Altar 4 y Torre 6. Así v32u se puede jugar sin objetos nuevos. (Corregido el 06/12: el plan decía 9 para Pandaren y
   Overcraft, pero la raza 9 no existe en el w3u; sólo hay 0-8.)

#### Implementado (06/12, preparado; .w3x sin armar)

`scripts/hacer-v32u.sh` comprueba los hashes de v32t, v32t-lan, v32u-b y el guardado de las 18:00, hace dos pasadas de
todo y sólo arma los `.w3x` con `hacer-v32u.sh armar` (regla «construir al final»). Salida: `v32u/war3map.j`,
`v32u-lan/war3map.j` y `v32u/puntos-v32u.json`.

- `terreno_v32u.py`: w3e del guardado sin Zbkl ni CAdi (ningún vértice los usa; 16 tiles y 2 cliffs); wpm y doo del
  guardado; w3i de v32t con límites de cámara, márgenes y tamaño del guardado (X -27136..29184, Y -31488..25344);
  imp sin los 45 BG_*.mdx y con 39 importados nuevos (1,25 MB, texturas ≤ 512, sin luces). Se mantienen de v32t:
  w3u, w3a, w3t, w3h, w3q, wts, mmp, war3mapMap.blp, war3mapUnits.doo, Misc y Skin. Sin shd, como v32t.
- `objetos_textos_v32u.py`: w3b y w3d del guardado con sus 961 `TRIGSTR_n` cambiados por el texto (el wts es el de
  v32t). Los 451 destructibles de v32t siguen iguales; hay 23 nuevos (Altar). En el w3d sólo faltan los Dg** de
  Battlegrounds. Los 286 tipos que usa el doo están definidos.
- `puntos_v32u.py`: puntos de las arenas nuevas desde `war3mapUnits.doo` de v32u-b, sólo los del componente
  transitable principal de cada zona; salida a ≥ 10 casillas libres junto a las tiendas; cámara 1,5:1 dentro de los
  límites. Costa 47/12/40, ESD 95/18/40, Panda Wars 61/9/4, Sanctuary 100/20/40 (de 164/28/83), Overcraft 82/20/40,
  Altar 61/11/34, Torre 30/3/10 por tramo.
  - Corregido el 06/12: no se pierde ningún marcador de la Costa ni del Altar. Sus cajas se solapan (x 17856-20608);
    los «descartados» de una eran los de la otra, que sí los usa. Sin usar sólo quedan los que pasan los topes
    (Sanctuary 64/8/43, ESD 20 de munición, Overcraft 5/6) y los de Laberinto y Santuario de la Torre (v32w).
  - **Grom (7):** con los marcadores nuevos de Leon (06/12, «usemos los nuevos que coloqué»), como la Costa: 92
    oleada, 20 tienda y 40 munición (de 92/22/51); salida, visión y cámara recalculadas. 16 marcadores del borde sin
    juego (Y -31488, X > 29120) llevados a la celda con paso más cercana dentro de los límites. Imagen:
    `work/.../puntos/grom-marcadores-v32u.png`.
- `v32u.py`:
  - Paso 0 (pantalla en negro): `Lst_Abrir` quita el negro y arranca el reloj de 45 s antes de montar nada; cada
    jugador se monta en su hilo (`Lst_AbrirUno`), con la cámara primero y «Tus mejoras» en otro hilo (`Lst_InfoUno`); `Info_EL` sólo para las 20 líneas visibles.
  - Paso 2: arenas viejas desplazadas (Swamped 286, Ciudad 298, Gold Port 210, VP 274, Toys 94+94, Costa 26,
    Grom 150 coordenadas); rects de visión y cámara que se salían, corridos dentro de los límites (también la visión
    de los tramos de VP); 9 puntos de Grom en el borde sur llevados a 64 del límite; `bj_mapInitialPlayableArea` y
    `DefineStartLocation` al mapa nuevo.
  - Escenarios 9-13 (`Esc_DatosV32u`, `DevWave_Marcadores9-13`, `DevTienda_Datos9-13`), Costa rehecha, ruta con
    `Esc_Sig` (0→1→2→3→9→6→7→10→11→12→4→5→13), `Esc_Final` = 13.
  - Tramos generalizados (`Tramo_Hay/Base/Max/Toca`): VP 3 tramos, Pandaren 2 (Panda Wars la wave 1, Sanctuary
    las 2-3), Torre 3 en v32u (Pueblo, Bosque, Hielo; los 5 en v32w).
  - Diálogo y charla: Altar usa el juego del Templo (8); ESD, Pandaren, Overcraft y Torre van sin diálogo ni charla
    hasta tener textos propios (`Esc_DlgEsc` = -1). Misiones propias para 9, 10, 11 y 13; Altar usa las del Templo.
  - **Música:** v32n quitó los temas 11-17 pero el script los seguía pidiendo (Swamped y Yetix sin música desde
    v32n). `Ronda_TemaIndice` usa ahora los temas 1-10 según la posición en el viaje. `DialogoTema` sigue sin
    archivo, como desde v32n.
- Revisado sin cambios: precarga (las razas provisionales ya están entre las de 0-8), `Res_Crear`, `Zon_Crear`,
  `Recarga_*`, `Caz_Lejos`, `Mal_Poner` (leen `Esc_TiendaN`/`Esc_RecN`).

Comprobado (**Validated**, estático): dos pasadas idénticas; pJASS correcto en v32u y v32u-lan; `revisar_puntos_v32u.py`
sobre los 13 escenarios: todos los puntos en casillas con paso y todos los rects dentro de los límites (0 fallos).
Sin comprobar: armado del .w3x, editor, juego, minimapa, red.

Comprobación (para hacer): pJASS de las dos variantes; verify; comparación por bytes de los miembros cambiados; todos
los puntos sobre casillas transitables; render del minimapa con los puntos.

### v32v: unidades de los escenarios nuevos y brasileños

Entregable: `objetos_v32v.py` y `v32v.py`.

1. **Razas nuevas.** ESD = elfos de la noche, Pandaren = tramo 1 y tramo 2, Torre = memes.
   - Antes, auditar los consumidores de `Raza`: barras, golpe, vuelo, `Raza_Distancia`, plurales de mutaciones, HUD
     y voces.
   - Ids zcNx/zeNx/zjNx con prefijos libres. Comprobarlo en el w3u de v32t antes de fijarlos.
2. **Tipos k 0..9 con variantes**, como VP (método de la sección «Variantes de comunes y élites por raza» del plan
   v30h). Overcraft y Altar: listas ya aceptadas (raza 9 y raza 4).
3. **Ciudad:**
   - los 13 brasileños con sus escalas;
   - el renegado TrollShaman;
   - jefes zj68 Negro Cabeza y zj69 Brazilian;
   - las 4 voces en la rueda de muertes (22050 mono, nivel por RMS).
4. **Imports:**
   - los modelos de `M/unidades-v32v/`;
   - las texturas de cada modelo (ShodoPan.BLP, FootBallLeopard.blp, SideralTexture.blp…);
   - los retratos sólo cuando aporten.

   Cada textura debe ser potencia de dos y no pasar de 512.

Comprobación: pJASS; que exista cada rawcode en w3u; cada ruta de modelo y de textura importada (el editor descarta lo
que no esté en la lista); peso total del mapa frente a v32t.

#### Implementado (06/12, armado; sin jugar)

Scripts: `objetos_v32v.py` (w3u, imp, iconos de barra, `razas.json`), `v32v.py` (j), `brasil_v32v.py` (archivos de los
brasileños) y `hacer-v32v.sh` (dos pasadas iguales, pJASS de normal y -lan, ids del j presentes en el w3u, armado).

- **Ids de raza con letra.** `Raza_Off(r)` = r×256 hasta 9 y (r+7)×256 desde 10: el tercer carácter pasa a 'A' 'B'
  'C' (':' ';' '<' no son seguros). Las 18 fórmulas `'xx00' + Raza*256` usan `Raza_Off`.
- **Razas nuevas** (copias de las filas de la raza 3, balance por tipo, aspecto y ataque del nativo):
  9 Overcraft, 10 'A' Bosque del Anciano (ESD), 11 'B' Panda Wars (Santuario tramo 1), 12 'C' Sanctuary (tramos 2-3).
  `Raza_DeEsc` las asigna; Tramo_Mover, Title_Partida y Etapa_Montar recalculan `Raza` al cambiar de tramo.
- **Altar (4):** fuera los dinosaurios en los tipos 0 1 3 7 9 (demonios fel, naga, infernal); Illidan jefe 9.
- **Variantes** 'zv' r k (común) y 'zw' r k (élite): los comunes se reparten mitad y mitad entre la tanda y las
  llamadas del jefe B (grupos 750+k y 850+k, dentro de los rangos que cuentan los contadores); las élites eligen base
  o variante al azar (`Raza_EliteId`); los portales usan `Raza_ComunId`. Si la variante no tiene el papel del tipo
  (cuerpo a cuerpo o distancia), conserva el ataque de la fila base.
- Tablas por id (barras, colisión siguiendo la cadena de copia con respaldo zj01, HUD, altura de vuelo con 49 elseif
  como máximo), `Raza_Distancia`, plurales y `Jefe_Cod` de las razas 9-12; precarga de las razas 0-12 y sus variantes.
- **Ciudad (6):** cada tipo con su brasileño como variante (modelo Fetish de «Attack of the Brazilians», escalas y
  ataque del original: chico 0,75, normal, tirador, grande 2, brujo, francotirador 3, zombi, Renegado TrollShaman,
  gigante 3, colosal 5); jefe 8 **Negro Cabeza** (FetishANIM4 de pattack, textura renombrada a FetishNegro.blp porque
  las dos versiones pedían «Fetish.blp») y jefe 9 **Brazilian**; Maxmaso sigue como común y élite 8.
- **Voces brasileñas:** 4 (bloques 31, 32, 38, 39; las demás eran copias), mono 22050 Hz, 32 kbps, nivel medio llevado
  a -13 dB (mediana de las PeruVoz). `Bra_Muere`: al morir un brasileño, 1 de 3, una de las 4, nunca la misma seguida
  y sólo si no suena otra.
- Imports nuevos 63: 46 iconos de barra, ShodoPan, Hydra Silver y Furbolg Bone Elder (con sus texturas en la raíz),
  Fetish, FetishNegro, TrollShaman, BTN/DISBTNFetish y BraVoz1-4. Cambia además JefeIconoRaza69.

Resultado: `TerrainDev-Titulo-v32v.w3x` 25.937.949 bytes (+1,0 MB frente a v32u), sha256 b82c54c9…; `-lan`
25.938.864, sha256 f96a1b07…. Validated: pJASS de las dos, dos pasadas iguales, 102 ids del j presentes en el w3u,
bytes-diff frente a v32u (cambian 5, nuevos 63, nada fuera), reextracción por hash de cada miembro cambiado o nuevo,
verify 948 legibles; elseif máximo 49 por función. Sin jugar: falta ver los modelos, escalas y voces en partida.
Lanzadores `entrar-v32v.sh` y `lan-v32v.sh`.

### v32w: Torre AAA completa

1. **Decorado y salas del generador de AAA**, recreados como doodads o destructibles fijos (sin azar): salas, muros y
   decorado por terreno, según `aaa-generador-v32u.md`. Los puntos se rehacen sobre ese decorado.
2. **Puertas entre tramos** como destructibles que el script mata. Al pasar el tramo k:
   - se abre la puerta k;
   - se activan los nPto y nPtB del tramo k + 1.
3. **Waves:** 10 en total, 2 por tramo.
   - Comunes y élites de memes y de AAA. Al final se mezclan unidades de todos los mapas.
   - Un minijefe por tramo, con su voz de entrada y de muerte (mp3 de WTFMiniboss).
   - Cuy Mágico y Sideral en los dos últimos.
4. **Identificar los bloques sin nombre** de Dark Citadel para cada minijefe:
   - Por el nombre MODL y las texturas de cada MDX; ya hecho: Sideral bebasaurio = bloque 301.
   - Por tamaño, como candidatos: Priest 105 KB = Sideral humano, OwlBear 73 KB = Pio Chicken, Hellscream 107 KB =
     El Turry. El resto está por hallar.

Comprobación: pJASS; que el recorrido de cada tramo esté abierto en el wpm con la puerta muerta; peso.

#### Implementado (06/12, armado; sin jugar)

Scripts: `memes_v32w.py` y `preparar-memes-v32w.sh` (archivos), `objetos_v32w.py`, `puntos_v32w.py`, `v32w.py`,
`hacer-v32w.sh`; lanzadores `entrar-v32w.sh` y `lan-v32w.sh`.

- **Tramos:** 5 saltos (Tramo_Mover), como VP y Pandaren: Pueblo, Bosque, Hielo, Laberinto y Santuario, con los
  marcadores de `Viaje-Puntos-v32u-b` (30/3/10 por tramo; Santuario 21 de oleada). Tramo_* 5..9, Tramo_Max 4, avisos con
  los 5 nombres. Cámara de la Torre ampliada a X -27136..8144, Y -31488..-7968 (1,5:1). `revisar_puntos_v32u.py`: 0
  fuera.
  - **Sin puertas ni salas del generador AAA** (puntos 1 y 2 de arriba): los tramos son saltos, así que no hacen falta
    para jugar. Quedan para una entrega aparte.
- **10 waves** sólo en la Torre (`Ola_Max`):
  - 2 jefes por wave, 20 puertas;
  - tipos: w + 2 por wave, hasta 10;
  - las 3 misiones del plan se repiten (`Mis_I`);
  - fin del mapa, Evo y misión larga tras la wave 10;
  - tramo nuevo al empezar las waves 3, 5, 7 y 9.
- **Raza 13 'D'** (filas copiadas de la raza 3, máscara de distancia 52):

  | k | Común / variante | Jefe |
  |---|---|---|
  | 0 | Manifestante / Virus Paillán | Pedro Castillo |
  | 1 | Policía antidisturbios (élite: Aníbal Torres) | Gahela |
  | 2 | Manifestante lanzapiedras (distancia) | Chupetín Trujillo |
  | 3 | Tío Quispe / Trollface | Faraón Love Shady |
  | 4 | Policía tirador / Robot incinerador (distancia) | El Turry |
  | 5 | Sicario (distancia) | Pio Chicken |
  | 6 | Macaco | Susana Elektra |
  | 7 | Leopardo / Maestro cocodrilo | Sideral |
  | 8 | Ogro friki | Sideral bebasaurio |
  | 9 | Moneda andante | Cuy Mágico |

  El tramo t trae los jefes 2t y 2t + 1: en su primera wave manda el 2t y en la segunda el 2t + 1. Sideral bebasaurio y
  el Cuy cierran en el Santuario.
- **Voces** (Dark Citadel «WTFMiniboss», bloques por name-recover; la del Cuy de la Torre AAA):
  - entrada del jefe que manda al presentar la wave; muerte de cada jefe;
  - Aníbal Torres al morir (1 de 3);
  - mono 22050, 32 kbps, -13 dB, como mucho 15 s con fundido;
  - una voz nueva corta la anterior.
- **Fuera** (texturas que la 1.27b no trae: HeroTinker, TinkerBuilding, Orccar): gnoll pirómano y los 3 robots de AAA.
  La araña «waifu» pide `Textures\UndeadAirBarge.blp`, que no existe.
- **Peso:** texturas a 256 en los comunes y 512 en los jefes (JPEG 85); modelos soldados y sin claves redundantes.
  `unidades-v32w/memes` suma 4,7 MB.
- **Comprobado:** pJASS de las dos variantes; dos pasadas iguales; ids del j en el w3u; bytes-diff frente a v32v
  (cambian 4, nuevos 71); verify 1019 legibles; reextracción por hash.
  - `TerrainDev-Titulo-v32w.w3x`: 29.625.225 bytes, sha256 7448565…
  - `-lan`: 29.624.820 bytes, sha256 69c4ad81…
- **Sin comprobar:**
  - todo en el juego;
  - que la «moneda» (WalkingBonus) y el plano de Paillán se vean bien como unidades;
  - el equilibrio de 10 waves con Evo y mejoras en cada una;
  - mezclar al final unidades de todos los mapas (punto 3 de arriba), que no se hizo porque `Raza` es global.

## Modelos optimizados (06/12, hecho)

Script `scripts/optimizar-unidades-v32v.sh FUENTES SALIDA`; las dos pasadas salen iguales. Hace tres cosas:
- suelda los vértices idénticos (`optimizar-decorado-v32u/soldar.cjs`, sin pérdida);
- quita las claves que la interpolación lineal reproduce: rotación 0,01 rad, posición 0,5;
- pasa la textura de la hidra a JPEG 85.

Además corregí `write.cjs`: normaliza el cuaternión de la clave intermedia. Los modelos «_opt» traen cuaterniones de
largo entre 0,996 y 0,999, y antes no se quitaba ninguna clave.

| Modelo | Antes | Después |
|---|---|---|
| ShodoPan.mdx | 201 KB | 97 KB |
| Hydra Silver.mdx | 517 KB | 385 KB |
| Hydra Silver.blp (256 px) | 235 KB | 89 KB |
| Furbolg Bone Elder.mdx | 188 KB | 93 KB |
| FootBallLeopardX_opt.mdx (leopardo) | 414 KB | 295 KB |
| SideralX2.mdx (Sideral bebasaurio, bloque 301 de DC) | 492 KB | 195 KB |
| **Total** | **2,05 MB** | **1,16 MB** |

Comprobado (**Validated**): los modelos se leen con war3-model y conservan secuencias, huesos, helpers, geosets,
triángulos, texturas, emisores y adjuntos.

No comprobado:
- No hay vista ni comparación de imagen de las animaciones. Por la tolerancia, el giro de cada hueso cambia como
  mucho 0,6°.
- No se han probado en el editor ni en el juego.

Pesan por sus claves, no por sus triángulos. Por eso no se reducen triángulos: el leopardo tiene 1506 y Sideral 1114.

## Riesgos y preguntas

- Más de 120 usos de `Esc_Elegido`. Una rama que falte manda el escenario nuevo al `else` (Yetix) sin error: auditar
  cada consumidor en v32u.
- `Raza` es global y la Torre mezcla razas en el tramo final. Hace falta revisar sus consumidores antes de v32w.
- Peso: v32t más los imports de las arenas nuevas, más unos 3,5 MB de unidades (menos 0,9 MB por la optimización).
  Medirlo en cada fase.
- Gahela: Leon confirma (06/12) que entran todos los minijefes, Gahela incluida.

## Estado y siguiente paso

- Hecho: terreno y puntos (guardado de 18:00 + v32u-b), listas de unidades aceptadas, modelos pesados optimizados.
- Hecho (06/12): fase v32u preparada y comprobada en estático (ver «Implementado»).
- Armado (06/12, Leon: «completa todo ello»): `TerrainDev-Titulo-v32u.w3x` 24.934.668 bytes, sha256 8b1f795c…;
  `-lan` 24.936.247, sha256 d26f6230…. Reextracción por hash de los 9 miembros cambiados y los 39 nuevos, bytes-diff
  frente a v32t (sólo cambian esos; fuera los 45 BG_*), verify 885 legibles. Lanzadores `entrar-v32u.sh` y
  `lan-v32u.sh`. Sin jugar.
- Siguiente: cuando Leon lo diga, `bash scripts/hacer-v32u.sh armar` (normal y -lan) y la `-prueba` con registro;
  prueba en red de 3-4 jugadores con muchas mejoras pasando del mapa 3 al 4 (pantalla de listos). Luego v32v.
- Armado (06/12): v32v (ver su «Implementado»). Siguiente: v32w Torre AAA; después, intro y selección.
- Armado (06/12): v32w (ver su «Implementado»). Siguiente: intro y selección (Leon: «luego pasaremos a hacer la intro
  y seleccion»); pendientes menores: diálogos y charla de ESD, Pandaren, Overcraft y Torre, puertas/decorado AAA.
- 06/12 21:20, Leon: v32w se cierra al terminar de cargar («unexpected error»). v32x (`hacer-v32x.sh`) corrige
  `umh1` guardado como texto (48 filas, también en v32v) y la precarga de destructibles `YN` de razas sin ellos
  (9-13). v32x sha256 6e803118…, -lan 08a611c6…; sin probar. Informe:
  `informes/errores/2026-12-06-212000-devmission-v32w-cierre-al-cargar.md`.

## v32y y v32z (06/12/2026) — sin probar

- **v32y** (`scripts/v32y.py`): arreglo del cierre al cargar desde v32n. 186 destructibles de piel apuntaban a texturas
  quitadas en v32n (DP04-08 = JefeRayo1..5, DT*, DPN*, YN*); `UserInterface_ApplySkin` las salta (`Skin_Falta`).
  v32y `bd5b2af6…`, -lan `b84e0fae…`, -diag `e4db2b42…`. Queda un segundo cierre desde v32m al entrar a la partida
  (búsqueda binaria), sin aislar.
- **v32z** (`scripts/v32z.py`, `hacer-v32z.sh`), petición de Leon para probar con jugadores: sin intro ni selección.
  `Inicio_Arranque` llama a `Ent_Azar` (a cada humano en partida una celda con personaje que nadie más tenga, por
  `Ent_Libre`, y la fija) y abre `Inicio_Entrar` → `Title_Exit` → `Title_Partida` → diálogo de llegada. Intro, título y
  selección siguen en el código. v32z `6ea3683b…`, -lan `313d515e…`, -diag `0c6b29ed…` (`diag_v32z.py`, también marca
  Inicio_Arranque, Ent_Azar y Title_Begin; `lat/v32z-diag.txt`). Lanzadores `entrar-v32z.sh`, `lan-v32z.sh`,
  `entrar-v32z-diag.sh`.

## v33a (06/12/2026) — sin jugar

Leon: «abre bien ahora» (v32z). Cambios (`scripts/v33a.py`, `objetos_v33a.py`, `hacer-v33a.sh`):
- Vida de jefes por jugador de más +25 % (w3q `Rdjv` gba1/gmo1 0,75 → 0,25).
- Música: `Ronda_TemaIndice` sortea un tema 1..10 por mapa (`Mus_Elegir`, sin repetir hasta gastar los 10) y
  `Ronda_TemaEmpezar` no reinicia el tema si ya suena.
- Presentación de jefes con la técnica de InventorySys (EquipmentCore `charModel`): 'dumi' (dummy.mdx de Vexorian,
  `SetUnitAnimationByIndex` 140 inclina «origin» hacia la cámara; `JefePres_ANIM`), colocado con HealthBars__Place y
  visible con `Hud_Ver`; el jefe es `AddSpecialEffectTarget(modelo, dumi, "origin")` sólo en el cliente de p, y
  `JefePres_Fin` lo destruye. Modelo = el de la unidad `zj` del jefe (`JefePres_Mdl`). **Hallazgo:** los
  `PresRaza*.mdx` de las piezas `yp` se quitaron en v32n; desde entonces la presentación salía sin jefes. Sin
  animación de ataque (la animación del dumi es la inclinación); escalas/orígenes de `JefePres_Medidas` eran de los
  modelos Pres: pueden necesitar ajuste.
- «Tus mejoras» entre mapas: clic en Entendido (zona 51) siempre lleva a listos (antes exigía Cua_Modo 5), y Esc
  también. Causa exacta del fallo sin aislar.
- v33a `2316971f…`, -lan `75f2e5b0…`; lanzadores `entrar-v33a.sh`, `lan-v33a.sh`.
- **v33b** (`v33b.py`, `objetos_v33b.py`, `hacer-v33b.sh`; Leon: «ya se puede usar la del mismo y no crear otro»): la
  presentación usa el id del jefe `zj` (tabla `JefePres_Mdl` por `zj`), sin precarga ni objetos `yp` (−140 unidades
  del w3u). v33b `dc99e5c2…`, -lan `cdd2c3fd…`; `entrar-v33b.sh`, `lan-v33b.sh`. Sin jugar.
- **v33c** (`v33c.py`, `hacer-v33c.sh`; Leon: prueba de hora): `JefePres_Iniciar` guarda la hora (`JefePres_Hora`) y
  pone las 12:00; `JefePres_Fin` la devuelve. v33c `79f9ba43…`, -lan `b5d591fc…`; `entrar-v33c.sh`, `lan-v33c.sh`.
  Sin jugar.
- **v33d** (`v33d.py`, `hacer-v33d.sh`; 07/12): cierre de todos al empezar la wave 1 del mapa 2 en la prueba de
  equipo con v33c (informe `informes/errores/resueltos/2026-12-07-010000-devmission-v33c-cierre-wave1-mapa2.md`). Quita la
  precarga de jefes por efecto de v33a. Pruebas desde el mapa 2: `-mapa2-nofix`, `-mapa2`, `-mapa2-sinbra`.
  v33d `ee54efff…`, -lan `cc79e76d…`, -mapa2-nofix `9b522c4d…`, -mapa2 `d699be05…`, -mapa2-sinbra `869ed43b…`.
  Sin jugar.

### v33e (07/12/2026) — interfaz dentro del mapa

Cierre en el mapa 2: las piezas de la interfaz se colocan desde el ojo de la cámara (~1597 al sur del héroe); al bajar
al sur de la Ciudadela (o VP, Grom, Torre, que llegan a Y -31488 con el mundo en -31744) salían del mapa y el juego se
cerraba. `UI_PonerYa` y `UI_Tick` limitan ahora X/Y a `GetWorldBounds` − 64. Mapas: v33e `5c7a5f9f…`, v33e-lan
`31d2f43c…`, v33e-mapa2 `065122ab…`; lanzadores `entrar-v33e.sh`, `entrar-v33e-mapa2.sh`, `lan-v33e.sh`. Validated;
sin jugar. Informe: `informes/errores/resueltos/2026-12-07-010000-devmission-v33c-cierre-wave1-mapa2.md`.

### v33f (07/12/2026) — toda la interfaz dentro del mapa

v33e siguió cerrando en el borde sur. v33f limita también textos (`s__UIText_update`), imágenes/botones/diálogo
(`s__Camera_win2World`) y `UserInterface_GetTerrainZ` a `WorldBounds` − 64. Margen de terreno necesario: ≥ 1600 al sur
de lo caminable (nada bajo Y -30080 en Ciudadela, VP, Grom, Torre) y ~320 a los lados. Mapas: v33f `5e5e7124…`,
v33f-lan `9c5761c8…`, v33f-mapa2 `0a428550…`. Validated; sin jugar.
v33f jugada por Leon (07/12, un jugador, v33f-mapa2): sin cierre en el borde sur; la interfaz se detiene en el límite. Tested in map; LAN pendiente.

### Terreno para margen de interfaz (07/12/2026)

`puntos/Viaje-Puntos-v33f.w3x`: copia de `Viaje-Puntos-v32u-b` (misma malla, doodads y paso que v33f). Leon cierra lo
caminable fuera de estas líneas: sur Y < -30080 (13 casillas; Torre, Ciudadela, VP, Grom), oeste X < -27264 (3
casillas; Torre) y este X > 29312 (3 casillas; Grom, Zandalari/Base Militar). Norte sin límite (la interfaz queda al
sur del héroe). Mapa con las zonas en rojo: `puntos/Viaje-Puntos-v33f-bordes.png`. Al volver: tomar malla, doo y w3i
como en v32u y recortar los tiles a 16.

### v33g (07/12/2026) — pieza limitada, pieza oculta

Petición de Leon: la pieza que tenga que limitarse al borde no se ve descuadrada. Cada bloque de límite marca
`UI_Fuera`; si se limitó, la pieza sube a 5000 (unidades en `UI_PonerYa`/`UI_Tick`, texttag en `s__UIText_update`, punto
de `s__Camera_win2World` para imágenes, botones y diálogo) y vuelve en la siguiente colocación dentro del mapa. No toca
escala 0 (`Hud_Ver`), ShowUnit, alfa ni `SetTextTagVisibility`: fin de mapa, habilidad de ocultar, tienda y diálogo siguen
mandando. Vale para los cuatro bordes. Mapas: v33g `e614c2fe…`, v33g-lan `d0368a03…`, v33g-mapa2 `c953620f…`.
Validated; sin jugar.

### v33h (07/12/2026) — aviso «Tocando el límite»

Depuración pedida por Leon (no debería pasar con el terreno ajustado): `UI_Limite(cam)` muestra en rojo «Tocando el
límite» 10 s al jugador de esa cámara cuando una pieza se oculta por el borde; como mucho una vez cada 10 s por jugador.
En todas las variantes. Mapas: v33h `9a18f17f…`, v33h-lan `1ba1623c…`, v33h-mapa2 `0d2c2ab2…`. Validated; sin jugar.
`puntos/Viaje-Puntos-v33f-sin-decorado.w3x` (sha256 `0f2faf67…`): la misma copia sin los 36.308 doodads (quedan los 17
especiales de terreno: cuevas/rampas), para que Leon ajuste los bordes. Al volver: tomar la malla (w3e) y los límites;
los doodads salen del mapa vigente; los que Leon añada en esta copia se suman aparte.

### v33i (07/12/2026) — todo el mapa sube 2048 en la malla ampliada — sin jugar

- Malla de Leon (`puntos/Viaje-Puntos-v33f-sin-decorado.w3x`, sha 7be45fd4…, 481×481, X -29696..31744,
  Y -32256..29184): su ampliación sola dejaba 768 al sur (hace falta ~1650). Todo el contenido sube 2048
  (16 casillas, múltiplo de 512 para los bloques de cliffs): márgenes desde lo caminable sur 2560, norte 1568,
  oeste 2304, este 2080.
- Terreno: `scripts/desplazar_v33i.py` (w3e de Leon subido y recortado a 16 tiles/2 cliffs, marcas de borde por
  posición; wpm en malla 1920×1920; doo +2048 y especiales +16/+20 casillas; inicios; regiones w3r; w3i de Leon).
- Script: `scripts/v33i.py` sube las tablas de puntos (DevWave_MarcaY, DevTienda_Y, Recarga_Y, Esc_*/Tramo_* y los
  rectángulos Esc_Cam/Esc_Vis/Tramo_Vis), menús 8700→10748, visión de menús, Ivan_PY, CHECK_DELTAZ_Y, precarga,
  Pozo del Sol, límites de main y DefineStartLocation; `bj_mapInitialPlayableArea` = área del w3i nuevo.
- Comprobado: 1961 puntos con el mismo paso antes/después; pJASS en las 3 variantes; bytes-diff sólo j, wts y terreno.
- Mapas: v33i a17f423f…, v33i-lan b230ed2c…, v33i-mapa2 c0023d69…; puntos editables subidos
  `puntos/Viaje-Puntos-v33i.w3x` 93a3d9ed… (decorado y 1399 marcadores subidos). Base de futuras ediciones.
- Pendiente: jugarlo (menús, cada escenario, borde sur de la Ciudadela sin «Tocando el límite»); quitar el aviso de v33h.

### v33j (07/12/2026) — pedidos antes de la prueba general — sin jugar

- Presentación de jefes: efecto en 'upjE' (copia de 'dumi' con umxp/umxr 0). 'dumi' es soldado de a pie y se inclinaba
  con el terreno.
- Subfusil +25 % (Arm_Dano 7-13 ×1,25 tras la igualación de v30p).
- Armas MVP: MVP 150 %, segunda 125 %, resto y cuchillo 100 % (antes 250/100/50); tarjetas con esos textos.
- «Entendido» entre mapas: no se encontró la causa leyendo (zona 51 y Shop_Clic correctos). v33j acepta 50-52 y muestra
  en rojo «Clic en zona k» al pulsar cualquier zona durante los listos: si no sale nada, el clic no llega al trackable.
  Esc sigue valiendo.
- Misiones: muestra previa 17 -> 8,5 s (Mis_Previa y los dos relojes de arranque).
- Jefes: salen cuando no queda ningún enemigo de la wave (Ola_Limpia sobre todo slot no jefe; fuera la salida a la
  mitad de v27l).
- Muerte de un jefe: Rfz_Matar cancela lo pendiente de sus llamadas (A 1100-1199, B 800-899) y mata a los vivos en
  cola, 1 cada 0,04 s.
- Enemigos lejos: Lej_Tic cada 0,5 s; a más de 2600 del héroe vivo más cercano, velocidad 522; al entrar a 2000
  recuperan la guardada.
- Negro Cabeza: la textura era el bloque 92 de pattack (256 px, de otro modelo); la suya es el bloque 56 «Fetish.blp»
  (128 px, nombre recuperado con `wc3ctl deprotect`). No era la optimización. Informe
  `informes/errores/2026-12-07-180000-devmission-v32v-textura-negro-cabeza.md`.
- Diálogos: Bosque (9), Santuario Pandaren (10), Overcraft (11) y Torre AAA (13) pasan directos a READY; el Altar
  (12) repite el del Templo y Grom (7) el de la selva Zandalari.
- Mapas: v33j 7c46df29…, v33j-lan 43191160…, v33j-mapa2 5e54d90f…, v33j-tienda 2f5b0ec9… (tras el diálogo del mapa 1,
  «Tus mejoras» y listos; después sigue al mapa siguiente).

### v33k (07/12/2026) — comunes y élites con el modelo de su jefe — sin jugar

Leon: en todos los mapas, como en el mapa 1, cada jefe tiene comunes y élites con su modelo, que salen desde su wave
(en el mapa 2 faltaba el Negro Cabeza).

- Revisión: 48 de los 84 jefes no tenían común o élite con su modelo:
  - completas: nagas (5) y no-muertos (2);
  - razas 7, 1, 3, 13 (Torre): faltaban todos;
  - el resto: faltaban algunos.
- `objetos_v33k.py` crea 41 comunes 'zb' r k y 48 élites 'zx' r k (89 filas; datos en `v33k-jefes.json`):
  - parten de la fila del jefe: modelo, icono, sonido, sombra, misil y movimiento;
  - toman del común o la élite: vida, daño, armadura, velocidad, habilidades, colisión;
  - escala: la del jefe / 4,3, mínimo 0,85; la élite, × 1,6;
  - alcance: el del común si el jefe ataca igual; si no, 100/130 de cerca o 600/650 a distancia.
- `v33k.py`:
  - **Comunes:** DevWave_JefeComun reparte, antes del reparto de cada fase (grupo 780 + k) y de cada llamada del jefe B (880 + k):
    - si el tipo ya sale: la mitad de los del tipo (un tercio con variante);
    - si el jefe sale antes que su tipo (p. ej. Peruana Sidosa en la wave 1): una parte media sacada de los demás tipos.
  - **Élites** (Raza_EliteJ): 1 de 2 (o 1 de 3 con variante) la del modelo del jefe. Además, 1 de 3 es la élite de un jefe ya visto cuyo tipo aún no sale.
  - Sólo desde la wave en que sale ese jefe (Raza_JefeVisto).
  - Registrados como su tipo: RazaC_K, RazaE_K, Mut_Comun, escala del HUD, barras, forma de golpe, IA y precarga.
  - El Negro Cabeza común y élite dicen las voces de brasileño.
- Mapas: v33k 34faf4bb…, v33k-lan d080a40e…, v33k-mapa2 92439241…, v33k-tienda 0261d694….


### v33k-zonas (07/12/2026) — diagnóstico de «Entendido»

«Entendido» sigue sin poder pulsarse en v33j-tienda; Esc sí funciona. Es la zona 51, la fila de y 795, con la placa CuaHitBtn sobre el terreno en X 4800. «Elegir» (y 700) usa la misma placa. Leon pidió verla en pantalla. `scripts/zonas_v33k.py` y `hacer-v33k-zonas.sh`, sobre v33k-tienda:
- zonas 40-53 en rojo (CuaHitVer.mdx, con TeamColor00);
- «Encima de zona k» al pasar el ratón;
- «Clic en zona k» al pulsar.

Mapa: c57de6d8…. Pendiente: lo que vea Leon.

### v33l (07/12/2026) — vuelven las texturas que quitó v32n — sin jugar

- Causa de «Entendido»: v32n quitó `war3mapImported\TitleHit.blp`, la textura transparente de las placas de clic (CuaHit*, HeroHit*); sin ella no se registraba el clic. También quitó `YtxChillStar.blp` (efectos de Yetix). v33l las importa de nuevo desde v32m. Informe: `informes/errores/2026-12-07-200000-devmission-v32n-texturas-podadas.md`.
- Fuera el aviso «Clic en zona k»; «Tocando el límite» se queda (Leon).
- Mapas: v33l 377f3591…, v33l-lan 098c4feb…, v33l-mapa2 57e9163c…, v33l-tienda e0d5d4ce….


### v33l-camara (07/12/2026): laboratorio de cámara tumbada, sin jugar

Leon quiere saber si se puede hacer una interfaz de selección con la cámara casi a ras de suelo, mirando en horizontal, y si los trackables responden así.

Montaje (`scripts/laboratorio_camara.py` y `hacer-v33l-camara.sh`, sobre v33l-tienda):
- **Sitio:** tras el diálogo del mapa 1, la cámara pasa a (-21760, -23808), donde el suelo es llano a 0.
- **Cámara:** mira al +Y. Ángulo 352, ZOFFSET 260, distancia 1650, campo de visión 70.
- **Placas delante:** verticales, de 220 × 110, en rojo. Cuatro alturas de centro (70, 200, 330 y 460) por cinco columnas.
- **Placas detrás:** una azul por altura, 500 más atrás, tapando a medias la columna central.
- **Avisos:** «Encima: …» al pasar el ratón y «Clic N: …» al pulsar.
- **Chat:** `-aoa`, `-z`, `-dist` y `-fov` cambian la cámara en vivo.

Mapa: 4e5b7d40…

Pendiente, según lo que vea Leon:
- si responden todas las filas, también la de abajo cerca de la consola;
- cuál de las dos recibe el clic cuando se solapan la roja y la azul;
- qué ángulos funcionan.

**07/12/2026, resultado de v33l-camara:** Leon lo vio negro y no le llegó ningún aviso. Pidió el día a las 12 y probarlo en un mapa vacío.

Se pasa a `LabCamara-vacio.w3x` (1fdba1cb…), construido con `scripts/laboratorio_vacio.py` y `hacer-lab-vacio.sh`. Sale de una copia de CalibracionYDWE.w3x; el original no se toca.
- **Terreno:** malla llana a 0, sin agua ni cliffs; doodads y sombras vaciados.
- **Script:** sólo el laboratorio.
  - Placas en (0, 0).
  - Sin niebla.
  - Hora fijada a las 12.
  - La cámara se reimpone cada 0,05 s.
  - Los avisos y los comandos de chat son los de v33l-camara.
- **Lanzador:** `entrar-lab-vacio.sh`.

Sin jugar. La causa del negro en v33l-camara queda sin averiguar.

**07/12/2026, LabCamara-vacio jugado por Leon:** las placas responden al ratón en las 4 alturas, incluidas la fila de abajo y las azules de detrás.

Leon pide ajustar la cámara y que las placas salgan proporcionadas. Se crea LabCamara-vacio2 (`hacer-lab-vacio2.sh`, `laboratorio_vacio.py ... 2`):
- **Cámara:** horizontal (aoa 360), mirando a la altura del centro de la cuadrícula (265). Así el plano de las placas queda paralelo a la pantalla y no se deforma.
- **Columnas:** cada 240, con huecos iguales a los de las filas (20).
- **Placas azules:** en x 120.

Sin jugar.

**07/12/2026, LabCamara-vacio2 jugado por Leon: «10/10 funciona bien».** Las placas salen rectas y proporcionadas, y responden al ratón en todas las alturas, también las azules de detrás. Queda como base de la interfaz de selección lateral: cámara aoa 360, ZOFFSET 265, dist 1650, fov 70.

## Historia del viaje de 13 (pedido de Leon, 07/12/2026) — escrita en v33m

Leon pide tres cosas:
- crear la historia y rehacerla para el mapeado nuevo, tanto la de llegada a cada mapa como las charlas al matar a los jefes;
- añadir diálogos cuando salen los enemigos, igual que las charlas tras los jefes.

Estado en v33l:
- **Llegada** (`Dlg_*`, 14 páginas, guion `scripts/dialogo_v30g/guion_v30g.py`): sólo 0-8 tienen texto propio. Los escenarios 9, 10, 11 y 13 se saltan (`Esc_DlgEsc` -1) y el 12 usa el del Templo.
- **Charla tras los jefes** (`Chr_Guion`, 3 frases): 27 guiones (9 × 3). Mismo hueco en 9-13; la Torre tiene 10 waves.
- **Textos viejos:** se escribieron para el orden antiguo, con el Templo Zandalari como destino, que ya no está en la ruta.

Volumen a escribir:
- llegada: 13 escenarios y el epílogo, 196 páginas;
- charlas tras los jefes: 46 (12 × 3 + Torre 10);
- charlas nuevas al salir los enemigos: 46.

Total: unas 470 frases.

### Arco propuesto (agente)

El destino ya no es el templo de Zandalar sino **la Torre**. Desde Swamped, los espíritus muestran a Cairne una torre que toca el cielo, donde llega lo que alimenta la grieta. Se respeta el canon de la guía de lore: natilla, Evo, los Evolucionistas (EVO), los Militares, Typhon y Pazuzu.

| # | Escenario | Gancho |
|---|---|---|
| 0 | Swamped | barriles de natilla; Evo aprende; visión de la Torre |
| 1 | Ciudad | puesto E-V-O; los brasileños llegan a la «fiesta»; el Soldado presenta a los Militares |
| 2 | Gold Port | capitán sin nombre, E-V-O en la vela; ruta de barcos |
| 3 | VP | demonios por la grieta; Vulcanus, cliente de EVO, quiere el Pozo del Sol |
| 9 | ESD | EVO riega con natilla las raíces del Anciano; misión de defenderlo; Shandris contagiada |
| 6 | Costa | marinos; el barco se hunde; transporte de los Militares derribado; tormentas que huelen a Typhon |
| 7 | Grom | natilla vendida como «fuerza de campeón» en la arena de los Baldíos |
| 10 | Pandaren | tramo 1: natilla en la cerveza pandaren; tramo 2: el Santuario cae (no-muertos, demonios, draeneis) |
| 11 | Overcraft | laboratorio escondido de EVO en el bosque; dragón verde |
| 12 | Altar | Terrallende: la grieta cruza mundos; el altar sólo recibe; EVO, mensajero de Typhon y Pazuzu; la Torre es la antena |
| 4 | Zona militar | soldados muertos como títeres; los Militares prestan el transporte |
| 5 | Yetix | Base Helada estafada; tanques hacia la Torre |
| 13 | Torre AAA | sede de EVO en la Ciudad (parte 2). Evo copia caras de carteles y televisión, de ahí los jefes meme. Cinco tramos: Pueblo, Bosque, Hielo, Laberinto y Santuario; el último jefe es el Cuy Mágico. Epílogo: cortar la señal y cruzar a Tubbyland. |

Los jefes de la Torre imitan a personas reales: se tratan como copias de natilla de los carteles, con humor sobre la situación y nunca sobre la identidad de nadie.

### v33m: la historia del viaje, hecha (07/12/2026)

Leon eligió las charlas nuevas «al aparecer los jefes» y aceptó el arco de la tabla anterior.

- **Llegada.** `scripts/dialogo_v33m/guion_v33m.py` tiene 13 diálogos más el epílogo, de 14 páginas cada uno, con los 9
  personajes. Van en orden de viaje.
  - Primer juego: Swamped, Ciudad, Gold Port, VP y ESD (70 páginas).
  - Segundo juego: Costa, Grom, Pandaren, Overcraft y Altar (70).
  - Tercer juego: zona militar, Yetix y Torre, más el epílogo en 42-55 (56).
  - Prefijos por juego: 6.252, 6.120 y 4.907 (tope 8.190).
- **Charlas.** Son 92: una al aparecer el primer jefe de cada wave y otra al morir los dos.
  - Las waves son 12 escenarios × 3 más los 10 tramos de la Torre.
  - Cada charla habla de los jefes de su wave.
  - Los jefes de la Torre que imitan a personas reales no se nombran: son «copias». Sólo el Cuy Mágico lleva nombre.
- **j (`scripts/v33m.py`).**
  - `Esc_DlgEsc` pasa a ser la posición de viaje (el Templo da - 1).
  - `Dlg_Abrir` y la precarga de `Etapa_Montar` eligen el juego por posición.
  - Las cargas de story.mjs pasan al formato v32n con `dialogo_v32n.py`.
  - `Chr_Guion` reparte en `Chr_G0..9`, con 10 ramas cada una.
  - Se añaden `Chr_Ola`, `Chr_Lanzar` y `Chr_Aparece`. Esta última se llama desde `DevJefe_Aparece` junto a
    `Luz_JefeEmpieza`, una vez por wave.
- **Efecto conocido.** Mientras suena una charla, `EvoH_Oculto` aparta las cartas, las misiones y las armas. Ahora
  también pasa durante la charla de aparición, en combate, unos 15 s.
- **Construcción.** `scripts/hacer-v33m.sh armar` hace dos pasadas, pJASS en las 4 variantes, reextracción, bytes-diff
  (sólo cambian j y wts) y verify.

| Mapa | SHA-256 |
|---|---|
| v33m | 8670450a |
| v33m-lan | 5da7b85e |
| v33m-mapa2 | f4d1c96f |
| v33m-tienda | aebf5fba |

- **Estado.** Tested in map: Leon jugó 2 h sin cierre, un jugador (07/12/2026). Sin multijugador.


## v33n (07/12/2026): pedidos tras jugar v33m

Sobre v33m. Tiene 4 variantes y se construye con `scripts/hacer-v33n.sh armar`. Cambian j, wts, w3u y w3b.

- **Escala 0 (w3u, `objetos_v33n.py`).** Las 89 comunes y élites con modelo de jefe (`zb`/`zx`, v33k) tenían
  `usca`/`ussc` con tipo 2 en lugar de 1 (real), y salían a escala 0. Se corrige con un recorrido genérico contra
  UnitMetaData. Detalle en `informes/errores/2026-12-07-230000-devmission-v33k-escala-cero.md`.
- **Iconos de jefe.** Se añade la escala 0,5 de `yi90`-`yi99` y `yiA0`-`yiD9` en `Hud_EscTipo`.
- **Pozo del Sol.**
  - En el w3u queda sólo con `Avul` (sin Aloc).
  - En VP Tramo 2, `Pozo_Defender` lo pasa al primer jugador y lo deja atacable. Se hace desde `Tramo_Entrar`.
  - Cada golpe enemigo le quita el 0,4 % de su vida máxima, como `Pro_Golpe`; el daño que no viene de la oleada se le
    devuelve.
  - Es blanco de la IA de oleadas y avisa al 50 % y al 25 %.
  - Si cae, derrota con `Pozo_Muere`.
  - `Pozo_Dorar` lo deja de nuevo invulnerable y neutral (`Pozo_Soltar`).
- **Costa.** En `Bolsa_Soltar`, si el punto no es transitable, se crea un objeto `ches` y la bolsa sale donde el motor
  lo deja. El radio de recogida pasa de 160 a 250, más el imán.
- **Overcraft.** `Ovc_Puertas` abre las 8 puertas `Bo04`/`Bo05`/`Bo07`/`Bo08` al empezar la partida. Comprobado en el
  doo: todas dentro de Rect(5800, 16000, 16600, 27000).
- **Indicadores.** Misión (`Obj_Ico`) y muestras (`Mue_Ico`) usan una sola pieza por jugador, igual que la caza
  (`Caz_Ico`). Las tres llevan su esfera como efecto pegado.
- **Torre.**
  - `scripts/torre_v33n.py` reproduce el generador del mapa original: Pueblo, Bosque y Santuario.
  - Hielo y Laberinto llevan sólo la torre.
  - Todos los tramos tienen en el centro la torre élfica grande `Bx0A` a escala 1,8.
  - Las piezas son destructibles nuevos `Bx00`-`Bx0A` con paso propio. Las puertas son de piezas sin paso con
    bloqueadores `YTpc`, cada 128.
  - El relleno al azar es aproximado (semilla fija), no idéntico al original.
  - Se quitan las piezas a menos de su radio + 64 de los puntos de oleada/salida, o + 250 de tienda/munición.
  - `Tor_Entrar` cambia el decorado al entrar y en `Tramo_Mover`.

| Tramo | Piezas | Puertas | Quitadas por puntos |
|---|---|---|---|
| 5 (Pueblo) | 305 | 5 | 35 |
| 6 (Bosque) | 215 | 4 | 12 |
| 7 (Hielo) | 1 | 0 | 0 |
| 8 (Laberinto) | 1 | 0 | 0 |
| 9 (Santuario) | 354 | 3 | 21 |

| Mapa | SHA-256 |
|---|---|
| v33n | 66a1fa78 |
| v33n-lan | 7f809508 |
| v33n-mapa2 | 498daae9 |
| v33n-tienda | 0a81e10d |

- **Estado.** Validated: pJASS en las 4 variantes, dos pasadas iguales, reextracción, bytes-diff y verify. Sin jugar.
