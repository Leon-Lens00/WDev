# Dev Mission v30a: sin diagnóstico de misiles y maná 100

Base: v29z (0c2b7876…, prueba 716c0b60…). Fuentes en `work/titulo-devmission-20261026/scripts/`:
`v30a.py`, `objetos_v30a.py`, `hacer-v30a.sh` (log `hacer-v30a.log`) y `entrar-v30a(-prueba).sh`.

## Pedido (02/12/2026)

- Leon: "los personajes estan con 85 de mana, eleji ivan y solo llegaba a 85, no daba para 100".
- Leon: "otro que pensaba en quitar esta ese guardado de punto que tiene los misiles y buscan en esa tabla cada vez que
  se lanza un misil".

## Maná

- Informe: `informes/errores/2026-12-02-devmission-v29y-mana-85.md`.
- Los personajes no son héroes, así que la inteligencia no suma.
- El w3u pone ahora maná 100 y regeneración 0,5/s. El maná inicial sigue en 30.

## Diagnóstico de misiles (MissileStats) fuera

**Qué hacía MissileStats en cada misil:**
- al crearlo y al terminarlo (`allocated`/`released`), y al prestar, devolver o retrasar el dummy del reciclador
  (`acquire`/`returned`/`delay`/`preload`):
  - buscaba o guardaba el handle del dummy en una tabla hash (`Table___ht`);
  - ponía un temporizador de 0 s para redibujar el tablero.
- Cada segundo recorría todos los dummies registrados (`inspect`).
- Sólo contaba y dibujaba el tablero `-misiles`: no corrige nada del juego.

**Cambios en el j (`v30a.py`):**
- Fuera las 10 llamadas desde MissileRecycler y Missile y `ExecuteFunc("MissileDiagnostics__Init")`. Las funciones
  quedan sin llamar.
- `Title_Init` ya no arranca `Title_HideBoard`. Era un temporizador cada 0,02 s que, sin tablero, nunca se pararía.
- `HealthBars`: fuera el `MultiboardDisplay` del tablero; `-misiles` sólo lo muestra si existe (ya no existe).
- El script comprueba que no queda ninguna llamada a MissileStats fuera de sus propias funciones.
- No se toca la biblioteca Missile original; sólo el j compilado del mapa.

## Estado

| Mapa | SHA-256 |
|---|---|
| v30a | `803eb66940ca3c3d52b83329d366adae0be04bf6ffd774ff1298cf05c68cad22` (82,0 MB) |
| v30a-prueba | `7ccc8653650804ae6a5eb220bc50d46d81dc7c3de1c6154e1c4bf323da07590b` |

- **Validated:**
  - pJASS correcto en normal y prueba;
  - dos pasadas iguales;
  - bytes-diff: sólo cambian j, w3u y wts;
  - reextracción por hash;
  - `mpq verify`: 1663 legibles.
- **Sin jugar:** maná 100 y R lanzable, disparos y técnicas con misiles igual que antes, rendimiento con muchas balas.

## Copia para leer en el editor (v30a-editor)

- `TerrainDev-Titulo-v30a-editor.w3x` (`e5684feb3e30d0c90194716fa42fd0edf80bc1ebea2f34d12d087a3c5ebc6fcb`), creada con
  `scripts/editor_v30a.py`.
- Es v30a con una carpeta más en los detonadores: "Código Dev Mission v30a (sólo lectura)", con el war3map.j entero en
  52 detonadores de texto, de unos 200 KB cada uno, cortados antes de cada `function`. Todos van desactivados.
- Sólo cambian wtg y wct; el j real es el mismo, así que la copia también se juega igual.
- No guardarla desde el editor: el editor regeneraría el j desde los detonadores viejos.

## Prueba de la tabla de choques de las balas (v30a-balas)

Leon: "crea 2 pruebas, 4 - 8 jugadores disparando ilimitadamente al alzar con eso apagado y otro encendido para ver el
impacto".

**Qué es la tabla:**
- `Bala_Rejilla`: libre o bloqueada por casilla de 16 y tamaño de bala. Sólo sirve a los radios 6, 16,2, 18 y 30, es
  decir subfusil y rifle sin Calibre grueso. Francotirador (15), escopeta (50) y misil (10) van siempre por el cálculo.
- `Bala_Suelo`: suelo por punto, y si el tipo de cada árbol bloquea.
- La rejilla no se vacía nunca: `Bala_Epoca` se queda en 1.

**Las dos pruebas:**
- `scripts/balas_v30a.py tabla|sin` sobre v30a-prueba; `hacer-v30a-balas.sh` (log `hacer-v30a-balas.log`).
- `sin` no guarda nada; el resultado de cada choque es el mismo y sólo cambia el coste.
- Tiradores simulados en una sola partida: unidades `dcst` (Aloc, Avul) del rojo.
  - Fases: 60 s sin tiradores, 120 s con 4, 120 s con 8 y 60 s sin.
  - Cada tirador dispara 10 balas/s en dirección al azar, con arma al azar entre subfusil, rifle, francotirador y
    escopeta T1, sin munición.
  - Cada 2 s salta a menos de 900 del sitio del héroe.
- Registro cada 5 s en `lat/v30a-balas-<modo>.txt`: disparos, comprobaciones, aciertos de la rejilla, cálculos, puntos,
  sondas, búsquedas de destructibles y árboles.
- MangoHud guarda un CSV en `v30a-balas-<modo>/mangohud/`.
- Mapas:
  - tabla `297f47a267b768dcf0b6e3e2b6b05ccf4f70193785a166ccb88f565140f63111`;
  - sin `e1ca81717a581e0aea3272fe10e59e07a9600e0a35cff8fb60f8de00c1f8917e`.
- **Validated:**
  - pJASS correcto;
  - dos pasadas iguales;
  - sólo cambian j y wts;
  - reextracción por hash;
  - `mpq verify`: 1663 legibles.
- **Sin jugar.** Leon lanza cada una, se queda quieto unos 6 min y cierra al aviso.

### Resultado (Leon jugó las dos, 02/12/2026; un jugador, mismo punto -5173, 2772)

Script de comparación: `scripts/analizar_balas_v30a.py LAT CSV DESFASE`.
- Desfase de la carga: sin 25 s, tabla 20 s, alineados a mano por el salto de FPS.
- Medido 5 s después de cada cambio de fase.

| Fase | sin: FPS / p50 / p99 / >100 ms | tabla: FPS / p50 / p99 / >100 ms |
|---|---|---|
| 0 tiradores | 69,1 / 14,8 / 19,7 / 0 | 68,8 / 14,5 / 20,3 / 1 |
| 4 tiradores | 74,1 / 17,9 / 34,6 / 7 | 80,6 / 12,8 / 34,1 / 3 |
| 8 tiradores | **26,6** / 43,1 / 188,4 / **69** | **71,5** / 16,1 / 37,6 / 6 |
| 0 otra vez | 74,1 / 13,6 / 22,0 / 0 | 70,7 / 14,2 / 21,6 / 0 |

**Por segundo con 8 tiradores:**

| | sin | tabla |
|---|---|---|
| Comprobaciones | 4124 | 4155 |
| Resueltas por la rejilla | — | 2214 (53 %) |
| Cálculos completos | 4124 | 1941 |
| Sondas de suelo | 36.821 | 26 |
| Búsquedas de destructibles | 4070 | 1912 |

**Conclusiones:**
- La tabla se queda. Lo caro es la sonda de suelo, y la tabla quita el 99,9 % de las sondas. Con 8 tiradores pasa de
  26,6 a 71,5 FPS.
- Con tiradores hay tirones de unos 180 ms en las dos pruebas. No dependen de la tabla; causa sin investigar.
- No había árboles cerca del punto (`arboles 0`), así que la parte de los árboles no se midió.
- `Bala_Suelo` terminó con 27.331 casillas en 6 minutos.

**Siguientes pasos posibles:**
- vaciar `Bala_Rejilla` al cambiar de mapa;
- ampliar la rejilla a todos los radios, para quitar las ~1900 búsquedas de destructibles por segundo que quedan
  (francotirador, escopeta y Calibre grueso).

### Tercera prueba: motor (SetUnitPosition)

Leon: "quita la explosion por choke de arboles y ponle SetUnitPosition, haber que pasaba".

**Qué cambia frente a las otras dos:**
- `Bala_Libre` siempre devuelve libre: no se comprueban ni el suelo ni los árboles.
- El dummy de cada bala recta (arco 0) lleva pathing activado y se mueve con `SetUnitPosition` en lugar de `SetUnitX/Y`.
- Si el motor deja el dummy a más de 2 unidades del punto pedido, ese tramo cuenta como pared.
- Las unidades se siguen comprobando igual.
- El registro añade `posiciones` y `desplazados`.

**Mapa:** `TerrainDev-Titulo-v30a-balas-motor.w3x` `936835d088653abda97fa3a6979bce5e91758dbefcaaf425f84ebc641159584a`.
Se construye con `hacer-v30a-balas.sh motor`; tabla y sin no se rehacen.

**Validated:**
- pJASS correcto;
- sólo cambian j y wts;
- `mpq verify`: 1663 legibles.

**Duda:** `dumi` lleva Locust y colisión 0, así que el motor podría no frenarlo nunca. En ese caso `desplazados` saldrá en 0
y las balas atravesarán todo.

**Resultado de motor** (Leon, 02/12/2026, segunda partida; la primera la cerró a los 30 s):

Desfase de la carga 30 s. Leon cerró en la fase 3.

| Fase | FPS | p50 | p99 | >100 ms |
|---|---|---|---|---|
| 0 tiradores | 68,5 | 15,1 | 21,6 | 2 |
| 4 tiradores | 78,0 | 13,1 | 25,0 | 2 |
| 8 tiradores | **70,9** | 16,2 | 29,5 | 1 |
| 0 otra vez | 68,8 | 15,3 | 19,6 | 1 |

- Con 8 tiradores rinde igual que la tabla (71,5 FPS) y con un p99 algo mejor. Mi previsión, que `SetUnitPosition`
  costaría como la sonda, era errónea.
- Cada bala hace unas 13 colocaciones, y cerca del 50 % de las balas acaban desplazadas por el motor.
- No se sabe cuántas de esas son choques reales (árboles, precipicios) y cuántas son falsas (enemigos o el héroe que
  apartan la bala antes del golpe). Hace falta contar impactos y paredes en tabla y en motor.

### Cuarta prueba: comparar (decide si conviene el motor)

Leon: "genera tu ultima prueba para decidir si esto conviene o no".

**Cómo funciona:**
- Las balas siguen frenadas por `SetUnitPosition`, como en motor.
- En cada tramo se pregunta también a la tabla de v30a si habría parado la bala allí. Esa respuesta sólo se anota; no
  cambia nada.
- La mitad de los disparos apuntan a un enemigo a menos de 1000, si lo hay.
- Fuentes: `comparar_v30a.py`, aplicado sobre la salida de `balas_v30a.py motor`. Se construye con
  `hacer-v30a-balas.sh comparar`.

**Clasificación de cada bala recta al terminar:**

| Clase | Qué significa |
|---|---|
| libre_ambas | Ninguna de las dos la para. |
| ambas | Las dos la paran a menos de 64 una de otra. |
| lejos | Las dos la paran, pero el motor más adelante. |
| falsa_u | Sólo el motor la para, con una unidad a menos de 150. |
| falsa_o | Sólo el motor la para, sin unidad cerca. |
| atraviesa | Sólo la tabla la habría parado; atr_golpe cuenta cuántas de ésas dieron luego a una unidad. |

**Mapa:** `TerrainDev-Titulo-v30a-balas-comparar.w3x` `64b2730d14a7a8adcb9fffe2df8c2455592c9ea0210602c5cd57da4566910f3b`.

**Validated:**
- pJASS correcto;
- dos pasadas iguales;
- sólo cambian j y wts;
- 1663 legibles.

**Criterio:** el motor conviene si `falsa_u + falsa_o + atraviesa + lejos` es pequeño frente a `ambas`, y `golpes` por
bala no baja. Los FPS de esta prueba no cuentan, porque hace las dos comprobaciones.

**Resultado de comparar** (Leon, 02/12/2026)

- Duración: llegó a 203 s, con la fase de 4 tiradores completa y 5 s de la de 8.
- Mismo punto que las pruebas anteriores (-5173, 2772). `arboles 0`: no hubo árboles cerca, así que sólo se comparó
  terreno, precipicios y agua.
- El registro corta las líneas largas (límite de Preload). Por eso `atraviesa` se calcula como resto y `atr_golpe` se
  perdió.

| Clase | Balas | % |
|---|---|---|
| balas en total | 5861 | 100 |
| libre_ambas | 2838 | 48 |
| ambas | 1958 | 33 |
| lejos | 817 | 14 |
| atraviesa | 229 | 4 |
| falsa_u | 19 | 0,3 |
| falsa_o | 0 | 0 |

**Conclusiones:**
- Los choques falsos por unidades son casi nulos, al contrario de lo que yo temía.
- De las 3004 balas que alguno de los dos para, el motor coincide en el 65 %. En el 35 % deja pasar la bala más
  lejos: o atraviesa el borde que la tabla para con el radio de la bala, o no la para.
- El motor coloca un punto sin tamaño (colisión 0), mientras que la tabla tiene en cuenta el radio de la bala (18).

**Recomendación:** mantener la tabla. Cuesta igual y respeta el radio de la bala. Los árboles quedan sin comparar.

### Quinta prueba: sin pathing

Leon: "quitando el set patching on".

**Comprobado en el w3u:** `dumi` no cambia `umvt`, así que hereda el movimiento a pie de hfoo. El campo `uhrt none` es la
regeneración de vida, no el tipo de movimiento. El pathing de una unidad está encendido por defecto y nada en el j lo
apaga para los dummies. Lo previsible es que salga igual que comparar.

**Qué cambia frente a comparar:**
- No se llama a `SetUnitPathing`.
- El registro va en dos líneas (`balas2`), porque Preload cortaba la línea larga.
- Los tiradores se centran en el héroe al empezar la fase 1 (a los 60 s), para que Leon se coloque junto a árboles.

**Mapa:** `TerrainDev-Titulo-v30a-balas-sinpathing.w3x` `78927acf2fb5186af37864f7c2fdfe8ab7577669c3480aeec881233c518d0ab5`.

**Validated:**
- pJASS correcto;
- sólo cambian j y wts;
- 1663 legibles;
- comparar sigue igual (64b2730d…).

**Resultado de sin pathing** (Leon, 02/12/2026)

- Duración: llegó a unos 131 s, es decir, la fase 1 entera y 50 s de la fase 2.
- Centro de los tiradores: (-2568, 2120).

| Medida | Valor |
|---|---|
| Colocaciones con `SetUnitPosition` | 40.466 |
| Desplazados | **0** |
| Balas en fase 1 | 2133 |
| atraviesa | 1572 (74 %) |
| libre_ambas | 561 |
| ambas, lejos, falsas | 0 |
| arboles | 0 otra vez |

- Sin `SetUnitPathing(true)`, el motor no frena nunca al dummy: las balas lo atraviesan todo.
- Corrige lo que dije antes de la prueba: con Locust el pathing no queda encendido por defecto, así que aquella
  llamada sí era necesaria.
- No hay movimiento que frene la bala con el terreno y la deje pasar por las unidades. La tabla sigue siendo la opción.
