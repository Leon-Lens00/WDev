# Dev Mission: segundo terreno y enemigos de pattack130

Estado: **evaluación (Scanned)**, 23/11/2026. No hay nada implementado todavía.

## Objetivo

Leon, 23/11/2026: "copiemos ese terreno y lo coloquemos en nuestro mapa, hacer mas amplia la zona para poder pegarla y
no choque con la otra, esto permitira jugar en otro terreno con nuevo enemigos". Las unidades con texturas
reemplazadas se harán con "una copia del modelo original … con dicha textura para no afectar a los originales".

El criterio de aceptación es poder jugar una partida en el terreno de pattack, con sus enemigos, sin que cambie el
aspecto de Swamped Temple ni el de las unidades del juego que comparten modelo.

## Fuentes

- Original: `~/Descargas/pattack130.w3x`, SHA-256 `0070c7df…`. Sólo se lee; la copia y lo extraído están en el
  scratchpad de la sesión (`pattack/`).
- Es un mapa protegido. Se recuperaron 84 de los 100 nombres de imports con las listas del juego; quedan 16 sin
  nombre (10 iconos, 3 modelos de efectos y 2 texturas).
- Base de Dev Mission: v22w (`TerrainDev-Titulo-v22w.w3x`).
- Método de cliffs: `WDev/skills/claude/build-warcraft3-vjass-127b/references/cliffs-por-doodads-127b.md`. Ya se
  probó en pattack el 23/11 y Leon dijo que salió «de maravilla».

## Hallazgos

### Script y oleadas

- El script viene optimizado: nombres ofuscados, rawcodes como enteros y fin de línea CR.
- Lleva un trigger de trucos con la frase `-marmota`. No se copia nada del script; sólo se usa como referencia.
- No hay unidades colocadas en el mapa: todas las crea el script.
- Cada oleada (1 a 10) usa tres tablas:

| Tabla | Unidades | Base | Modelo | Vida de la oleada 1 a la 10 |
|---|---|---|---|---|
| Comunes `A[i]` | n001 n000 n002 n006 n007 n009 n00A n00B n00C n00D | nzom | Zombie, textura **reemplazada** | 190 → 4000, escala 1,2 → 2,55 |
| Tanques `Sv[i]` | n00F n014–n01C | nzom | OgreOneHeaded, textura **reemplazada** | 285 → 6000, escala 1,0 → 1,9 |
| Jefes `B[i]` | u007 h009 o002 n00E u009 u005 u006 u000 o004 e002 | varias | véase abajo | 620 → 10000 |

- Jefes, en orden de oleada:

| Oleada | Unidad | Base y modelo |
|---|---|---|
| 1 | u007 | ghoul |
| 2 | h009 | footman |
| 3 | o002 | wind rider |
| 4 | n00E | warlock, escala 1,5 |
| 5 | u009 | gárgola |
| 6 | u005 | necromancer |
| 7 | u006 | abominación con el modelo del Cazador de demonios |
| 8 | u000 | wyrm de escarcha |
| 9 | o004 | NagaSummoner, textura **reemplazada** |
| 10 | e002 | mountain giant |

- Otros enemigos:
  - u001: modelo importado `Fetish.mdl`, 150000 de vida;
  - o001: araña negra;
  - n013: modelo de Anub'arak;
  - h00B: campesino, textura **reemplazada**.
- Ninguno de los enemigos de las oleadas cambia los datos de daño. Las vidas están pensadas para los héroes de
  pattack.
- Los nombres originales de los enemigos son insultos étnicos ("Peruano", "Negro…", "Peruana Sidosa").

### Texturas reemplazadas

pattack importa estas texturas con la ruta del juego. Si se copiaran así, cambiarían todas las unidades que usan
esos modelos:

- `Units\Creeps\Zombie\ZombieA.blp`
- `Units\Creeps\OgreOneHeaded\OgreOneHeaded.blp`
- `Units\Naga\NagaSummoner\NagaSummoner.blp`
- `Textures\Peasant.blp`
- `Units\Creeps\Zombie\ZombieDeath1.wav`: vacío, silencia la muerte del zombi.

Método propuesto, siguiendo la idea de Leon:

1. Extraer el modelo del juego (`war3.mpq`/`War3x.mpq`), por ejemplo `Units\Creeps\Zombie\Zombie.mdx`.
2. Guardarlo como `war3mapImported\PtZombie.mdx` (también el `_Portrait`).
3. Cambiar dentro del modelo la ruta de su textura a `war3mapImported\PtZombieA.blp`.
4. Importar la textura de pattack con esa ruta nueva.
5. Las unidades nuevas apuntan a la copia; el modelo y la textura originales no se tocan.

Para el sonido de muerte basta un `AnimSounds` propio o dejarlo como está; queda a elección de Leon.

### Terreno

| | Dev Mission v22w | pattack130 |
|---|---|---|
| Tileset | Z (Ruinas sumergidas) | Y (Ciudad) |
| Malla | 224 × 160 casillas, de (-15360, -9216) a (13312, 11264) | 96 × 96, de (-6144, -6144) a (6144, 6144) |
| Área jugable | 199 × 133 | **84 × 84**: X -4864..4864, Y -5376..4864 |
| Tiles en uso | 10: Zvin Zgrs Zsan Avin Zdtr Ztil Zdrt Zdrg Zbks Zbkl | 7 en la zona jugable: Ygsb Ysqd Yblm Ydrt Ydtr Ywmb Ybtl |
| Cliffs | CZdi, CZlb | CYdi, CYsq |
| Relieve | capas 2–14, 152 rampas, agua | sólo capas 2 y 4, sin rampas ni agua |
| Doodads | 5721 | 1685: 1431 árboles VTlt, 129 ZPfw, muros YSw0/YSw2… Todos del juego |

Límites y cómo encajarlos:

- **Tamaño (256 casillas por lado en el editor de 1.27b).** Al este no cabe: 224 + 84 > 256. Al **norte** sí:
  160 + 84 de zona jugable + 4 de separación + los 12 del borde actual = 256 justas.
  - Crecer al norte no mueve las coordenadas de lo que ya existe; así se hizo en v14e. Los menús en (0, 8700) y
    los doodads especiales quedan donde están.
  - Las coordenadas de pattack se mantienen en X y se suben unas **+17152 en Y**. La nueva zona jugable sería
    X -4864..4864, Y 11776..22016.
- **Tiles (máximo 16 por mapa).** 10 + 7 = 17: sobra uno. Ywmb sólo tiene 10 vértices, así que se pinta con Ysqd
  y quedan 16 justos. No queda sitio para tiles nuevos en ningún terreno.
- **Cliffs (máximo 2 tipos).** pattack lleva otros dos. Se dibujarían como doodads (`Y_Cliff`), ya probado en
  pattack. Hay que vaciar las piezas nativas, y eso afecta también a Swamped: sus cliffs tendrían que ir por
  doodads igual, como en `SwampedTemple-cliffs4.w3x`. Es la parte más grande del trabajo.
- **Luz y clima.** El tileset principal sigue siendo Z, así que la luz del día y la noche de Ruinas también se
  aplicaría a la ciudad. Hay que verlo en el juego.
- **Pathing (wpm) y sombras (shd).** Se copian por casilla desde pattack, con el mismo desplazamiento.
- **Minimapa y cámara.**
  - Cada jugador usaría los límites de su arena; `SetCameraBounds` es local y sólo visual.
  - Con el mapa más alto, el minimapa encaja la zona con otra proporción. Hay que revisarlo, como en v14j.

### Lo que no hace falta

- No hay unidades colocadas, regiones útiles ni script que portar.
- Las oleadas, la tienda y las cartas son las de Dev Mission; sólo cambian el lugar y los enemigos.

## Decisiones de Leon antes de implementar

1. **Cómo se elige el terreno.** Opciones:
   - en el menú de título, antes de empezar;
   - al azar;
   - pasar a la ciudad tras ganar en Swamped.
2. **Vida y daño de los enemigos.** Opciones:
   - las fórmulas de Dev Mission (6 × J por tipo, élites y jefe) con estos modelos;
   - las vidas de pattack.
3. **Nombres de los enemigos.** Se proponen nombres propios en lugar de los originales.
4. **Cliffs de Swamped por doodads.** Ya se aceptó en el mapa de pruebas. Pasarlo al mapa entregado es requisito
   para traer los cliffs de ciudad.
5. **Puntos de la ciudad.** Leon coloca los de oleada (`nPto`), tienda (`nPtA`) y munición (`nPtB`) en la copia
   ampliada en el editor, como en Swamped. Ahora el tope es de 100 puntos de oleada; habría que separarlos por
   arena.

### Respuestas de Leon (23/11/2026)

- Nombres: se quedan los originales por ahora para no perderse; Leon los cambia después.
- Cliffs: de momento los del bioma actual (CZdi/CZlb) también en la ciudad. Los cliffs de ciudad por doodads quedan
  para después, así que la fase 2 se aplaza.
- Suelo: Leon propuso `SetTerrainType`, que sí existe en el common.j de 1.27b. No hace falta, porque los 16 tiles
  caben en el w3e. Queda como opción para un tercer terreno, pero antes hay que probar si respeta el límite de 16.
  No actualiza el minimapa.
- Cantidad de enemigos:
  - Jefes: alcanzan para 10 rondas, 1 por oleada; nosotros tenemos nj00–nj0A.
  - Comunes: pattack sube de nivel el mismo zombi y el mismo ogro en cada oleada. Dev Mission, en cambio, añade un
    tipo nuevo por ronda: 10 tipos, cada uno con su élite.
  - Contando los extra de pattack salen unos 10 modelos distintos: araña, Anub'arak, Tuskarr, dark minion, aldeano,
    campesino, carro, Fetish, zombi y ogro. Hay que confirmar cuáles de ellos son enemigos.

### Decisiones de Leon, segunda ronda (23/11/2026)

- **Tamaño.** Leon dice que su editor amplía hasta 480 y que él amplía el mapa.
  - Copia base: `work/titulo-devmission-20261026/puntos/Ciudad-Ampliar.w3x`, idéntica a
    `Swamped-Puntos-v14g.w3x` (225 × 161 vértices, la misma malla de v22w), SHA-256 `af0af8bc…`.
  - Pedido: ampliar sólo al norte, 100 casillas o más, sin pintar nada.
  - De su guardado se toman las filas nuevas y el w3i; lo demás sale de v22w, como en v14e y v14j.
  - Pendiente: comprobar en el juego que 1.27b carga un mapa de más de 256 casillas.
- **Enemigos.** Un tipo de unidad de pattack por ronda, que también hace de élite y de jefe de esa ronda, igual que
  el sistema actual. Los 10 tipos se eligen entre los modelos de pattack.
- **Puntos.** Cuando el terreno esté pegado, se entrega a Leon otra copia para que coloque los puntos de la ciudad:
  enemigos `nPto`, tienda `nPtA` y recargas `nPtB`.

## Fases propuestas

1. **Terreno.** Ampliar la malla al norte, copiar casillas, tiles, capas, pathing, sombras y doodads de pattack
   con el desplazamiento, y reasignar Ywmb.
   - Comprobar: abrir una copia en el editor y en el juego (sin oleadas), con capturas de las dos zonas y del
     minimapa.
2. **Cliffs por doodads en las dos zonas.** Vaciar las piezas nativas y generar bloques 4×4 para Swamped (Z) y
   para la ciudad (Y).
   - Comprobar: bordes negros al mover la cámara y la luz de los suelos.
3. **Modelos copiados.**
   - Zombie, OgreOneHeaded, NagaSummoner y Peasant con textura propia.
   - Imports que hagan falta: Fetish y los efectos que usen los jefes elegidos.
   - Comprobar: visor 3D y luego el juego. Swamped sigue igual y un zombi del juego conserva su textura.
4. **Enemigos de la ciudad y elección de arena.** Tablas de oleada por arena, puntos `nPto` por arena y límites
   de cámara por jugador.
   - Comprobar: registros de `-prueba` con la arena, cada oleada y los rawcodes creados. LAN, porque la cámara
     usa `GetLocalPlayer`.

## Próximo paso

Leon amplía `puntos/Ciudad-Ampliar.w3x` al norte. Después: pegar el terreno de pattack (fase 1), entregarle la copia para los puntos y elegir los 10 tipos.

## Pendiente fuera de este plan

- Git LFS para los `.w3x` de WDev: `git-lfs` no está instalado. Instalarlo es un cambio del sistema, que hace
  Leon.

## Fase 1 en curso: terreno pegado en la copia del editor (23/11/2026)

- **Guardado de Leon.** `puntos/Ciudad-Ampliar.w3x`, SHA-256 `4044b324…`.
  - Lo amplió a 480 × 480 casillas por los cuatro lados: origen (-32256, -32256).
  - Swamped conserva sus coordenadas del mundo: casillas x 132..356, y 180..340.
  - En la zona vieja sólo cambió la marca de borde. Los doodads especiales pasaron a las casillas correctas (+132,
    +180).
  - Área jugable: casi todo el mapa (465 × 468).
- **Pegado.** `scripts/ciudad_pegar.py` genera `puntos/Ciudad-Puntos.w3x`. La vista cenital está en
  `puntos/Ciudad-Puntos-vista.png`.
  - Pattack se coloca con +17920 en Y: zona jugable X -4864..4864, Y 12544..22784.
  - Se añaden 1685 doodads y 6 tiles Y (16 en total).
  - Lleva una franja de 8 casillas, y su borde y la franja no tienen paso.
- **Comprobado.** Reextracción por hash de w3e, wpm, shd y doo; w3i y Units sin tocar; `mpq verify` correcto.
- **Pendiente.**
  - Abrirlo en el editor y que Leon coloque los puntos.
  - Probar en el juego si 1.27b carga 480 × 480.
  - El editor estiró hacia el oeste las filas del borde de Swamped en franjas de tierra con paso. En la versión de
    juego hay que cerrarlas o fijar límites de cámara y paso por arena.

### Recorte (23/11/2026)

Leon, al abrir el mapa de 480: "crees que lo puedes recortar? o agregar pendientes alredor como limites del mapa
original".

- `scripts/ciudad_recortar.py` genera `puntos/Ciudad-Recortado.w3x`; la vista está en
  `puntos/Ciudad-Recortado-vista.png`.
- **Tamaño.** 224 × 272 casillas, con el origen de Swamped (-15360, -9216). Las coordenadas del mundo no cambian y
  los doodads especiales vuelven a sus casillas originales.
- **Bordes negros.**
  - Swamped lleva el de su mapa original y la ciudad el de pattack.
  - El agua entre las dos también es borde.
  - Fuera de las dos arenas no hay paso.
- **Datos del mapa (w3i).** Márgenes 15/10/15/12. Cámara X -12928..11520, Y -7040..23808.
- **Comprobado.** Reextracción por hash de w3e, wpm, shd, doo y w3i; `mpq verify` correcto. Falta verlo en el
  editor.
- Sigue pendiente comprobar que el juego carga un mapa de más de 256 casillas: el alto es 272.

### Guardado de Leon con cliffs y puntos (23/11/2026, 10:48)

`puntos/Ciudad-Recortado.w3x`, SHA-256 `9fc7c547…`. Copia y archivos extraídos en `puntos/guardado-ciudad-1048/`.

- Leon añadió cliffs alrededor de las arenas. Lo de fuera quedará bajo la máscara negra.
- El editor recalculó el borde negro sólo con los márgenes del w3i, así que el agua entre las dos arenas ya no es
  borde.
- Paso: desde un `nPto` de Swamped no se llega a pie a ninguno de los 101 de la ciudad (búsqueda en el wpm). La Y
  máxima alcanzable es 5600. Los voladores no quedan cerrados.
- La lista de cliffs incluye un tercer tipo, `CYsq`, pero ningún vértice lo usa: sólo 0 (CZdi) y 1 (CZlb). Al
  construir se puede quitar de la lista.
- Puntos colocados:

| Arena | `nPto` (oleada) | `nPtA` (tienda) | `nPtB` (munición) | `hpea` | `sloc` |
|---|---|---|---|---|---|
| Ciudad | 101 | 10 | 26 | 10 | — |
| Swamped | 100 | 10 | 20 | 10 | 2 |

- La ciudad tiene 101 `nPto`, uno más que el tope `WAVE_MAX_POINTS` de 100. Los puntos se separarán por arena.
- Siguiente paso: la versión jugable sobre v22w.
  - Se toma de este guardado la malla, el w3i, el wpm, el shd y los puntos de la ciudad. Los doodads son los de
    v22w más los de pattack. Los especiales van en las mismas casillas.
  - Elección de arena, 10 tipos de enemigos de pattack (tipo, élite y jefe por ronda) y cámara por arena.
  - Primera prueba: comprobar que 1.27b carga 272 casillas de alto.

## v22x: la ciudad como arena predeterminada (23/11/2026)

Leon: "sera por nuestra intro, de momento useamos ese nuevo terreno como predeterminado". Elegir la arena en la intro
queda para después.

- `scripts/terreno_v22x.py`: une el terreno de v22w y el del guardado.
  - De v22w: filas de vértices 0..159, y las casillas 0..158 de pathing y sombras.
  - Del guardado: lo demás. La fila 160 sólo donde Leon la cambió (121 vértices).
  - Del guardado: borde negro, lista de tiles y límites del w3i (sobre el w3i de v22w).
  - Cliffs: sólo CZdi y CZlb.
  - Doodads: los 5721 de v22w más los 1659 de la ciudad.
- `scripts/v22x.py`:
  - 100 de los 101 `nPto`.
  - 10 `nPtA`, con el facing del `hpea` más cercano.
  - 26 zonas de munición: `p * 26 + z` y recorridos hasta 25.
  - Inicio alrededor de (-128, 17728).
  - Visión de la partida en el rectángulo de la ciudad.
  - Cámara del mapa hasta Y 24064.
  - Enemigos, intro, menús y tienda sin cambios.
- `scripts/hacer-v22x.sh`: comprueba que las bases son v22w y que el guardado es `9fc7c547…`. Reextrae por hash el j
  y los 5 archivos de terreno, y sólo esos cambian. `mpq verify` correcto.
  - v22x: `6aa7f248…`.
  - v22x-prueba: `dd4ebcc7…`.
- Estado: **Validated** (pJASS correcto en las dos). Sin jugar.
- Qué mirar en la primera partida:
  - que 1.27b cargue el mapa de 224 × 272;
  - que el héroe aparezca en la ciudad y las oleadas salgan de sus puntos;
  - que la tienda baje en los `nPtA` y haya munición en los `nPtB`;
  - los menús en la franja de Swamped;
  - el minimapa, que ahora abarca las dos arenas;
  - que la cámara no se vaya a Swamped durante la partida.
- Siguiente fase: los 10 tipos de enemigos de pattack, cada uno con su élite y su jefe.

## v22x jugada y v22y: minimapa (23/11/2026)

- v22x-prueba, **Tested in map** según sus registros: el mapa de 272 de alto carga en 1.27b; oleadas, élites, bolsas en
  coordenadas de la ciudad, habilidades y cartas funcionan. Leon: "va bien". Sin línea de Segundo aliento (partida corta).
- Defecto visto por Leon (captura): el cuadro del minimapa sobresalía por arriba de la consola y la cámara aparecía arriba.
  Causa: v22x puso límites de cámara de todo el mapa (25472 × 31360, más alto que ancho); el minimapa encaja ese
  área y, como en las pruebas de v14j con límites casi cuadrados, el cuadro sobresale. En Swamped eran 1,5:1.
- v22y (`scripts/v22y.py`, `hacer-v22y.sh`, sólo el j): menús, intro, tutorial y tienda vuelven a los límites de
  Swamped (arriba 9728); la partida usa `Arena_Camara`, X -8192..7936 e Y 12288..23040 menos márgenes (1,5:1, la ciudad
  centrada), al entrar (Title_Partida) y al cerrar tienda o cartas (Shop_Cerrar, Cua_MuestraFin).
  - v22y `49bea04a…`, v22y-prueba `0cd63357…`; pJASS correcto, j reextraído igual, sólo cambian j, (attributes) y
    (listfile); mpq verify ok. **Validated**; falta verlo en el juego.
- v22y jugada por Leon: minimapa bien ("mejoro"), pero la cámara quedó fuera de la ciudad (recuadro blanco debajo del
  minimapa, vista negra). Causa probable: la cámara del héroe es `SetCameraTargetController(Camera_DummyUnit, x, y)` con
  la unidad en (0, 0), en Swamped, fuera de `Arena_Camara`; en v22x los límites incluían (0, 0).
- v22z (`scripts/v22z.py`, `hacer-v22z.sh`, sólo el j): Title_Partida lleva las `Camera_DummyUnit` a (-128, 17728) antes
  de los límites; `applyCameraForPlayer` resta la posición de la unidad. La tormenta sigue a esa unidad: ahora en la
  ciudad. v22z `5be8d747…`, v22z-prueba `83413d1e…`; pJASS y reextracción correctos. **Validated**; falta verlo en juego.
- v22z jugada por Leon: "ahora si esta correcto" (cámara y minimapa). **Tested in map** para la cámara y el minimapa
  en la ciudad. Método anotado en la skill mapa-dev-mission, sección "Arena nueva o terreno agregado".

## v23c: enemigos de pattack por ronda (23/11/2026)

Leon: "ahora si vamos con la siguiente de crear las unidades propias del mapa"; la ronda 1 con el campesino de textura
propia, "con mas escala y sin olvidar subir su area de seleccion"; las rondas sin nombre con sus modelos
(`/home/snz/Documentos/models`, copiados a `modelos/leon-v23c`); y los jefes "todos del mismo tamanio".
Sobre v23b. `scripts/enemigos_v23c.py` (objetos, modelos, texturas, imports), `scripts/v23c.py` (j),
`scripts/medir_mdx_v23c.py`, `scripts/slk_v23c.py`, `hacer-v23c.sh`.

| Ronda | Id | Nombre | Modelo | Escala común / élite / jefe |
|---|---|---|---|---|
| 1 | nmcf | Peruano Obrero | Peasant con textura de pattack | 1,6 / 2,56 / sin jefe |
| 2 | nlpr | El Caníbal | Ghoul | 1 / 1,6 / 8,31 |
| 3 | ntrh | Warlock (distancia) | ChaosWarlock | 1,5 / 2,4 / 6,65 |
| 4 | nmtw | Peruano Tanque | OgreOneHeaded con textura | 1,2 / 1,92 / 6,38 |
| 5 | nmsn | Negromancer (distancia) | Necromancer | 1 / 1,6 / 6,5 |
| 6 | nlds | Peruana Sidosa (distancia) | NagaSummoner con textura | 1 / 1,6 / 4,09 |
| 7 | nmmu | Black Spider | SpiderBlack | 0,7 / 1,12 / 3,92 |
| 8 | nnsw | Matias (distancia) | de Leon (VillagerKid1) | 1,8 / 2,88 / 14,23 |
| 9 | ntrg | Maxmaso | de Leon (ogro) | 1,8 / 2,88 / 6,38 |
| 10 | ntrd | Peruano de la Montaña | MountainGiant | 1 / 1,6 / 3,71 |

- Mismos ids: oleadas, élites, jefes y cartas sin cambios. Vida, daño, armadura y velocidad siguen siendo los nuestros.
- Selección = la de la unidad del juego con ese modelo, en la misma proporción que la escala (regla anotada en
  `object-data-127b.md`). El área de impacto (`UnitHitShape`, 36 × selección) pasa a esos valores.
- Jefes: tamaño 858 (mayor de alto, ancho y largo de Stand × escala), igual para todos. Barras de vida por encima del
  modelo, ahora también en los comunes.
- Textos de mutaciones: Espinas ("rondas 3, 9 y 10") y Red de pesca ("Negromancer").
- v23c `b3c7c5e2…`, v23c-prueba `bfd91b5d…`; pJASS correcto, reextracción igual, cambian j, w3u e imp y se añaden 12
  archivos. **Validated**; sin jugar.
- Pendiente: presentación del jefe (PresJefe), icono de su barra (JefeIcono) y su nombre en imagen (JefeNombre)
  siguen mostrando las criaturas anteriores; iconos de Matias y Maxmaso son los del juego (niño y ogro).

## v23d: presentación del jefe con los modelos de pattack (23/11/2026)

Leon, tras v23c: "Sí, sigue". Sobre v23c. `scripts/jefe_pres_v23d.py` (recursos, mismo método que v17h-v17k),
`scripts/v23d.py` (JefePres_Medidas), `hacer-v23d.sh`; medidas en `v23d/medidas-jefes-v23d.json`.

- PresJefe2..10: el modelo del jefe de cada ronda girado 35° y encajado en 560 × 560 px (fórmula de v17i).
- JefeIcono2..A (icono de la barra): El Caníbal BTNGhoul, Warlock BTNChaosWarlock, Peruano Tanque y Maxmaso
  BTNOneHeadedOgre, Negromancer BTNNecromancer, Peruana Sidosa BTNNagaSummoner, Black Spider BTNSpiderBlack, Matias
  BTNVillagerKid2, Peruano de la Montaña BTNMountainGiant.
- JefeNombre2..10: los nombres de v23c en imagen (Friz Quadrata, colores del HUD).
- Se reemplazan 27 miembros que ya estaban en v23c y el j; nada más cambia (bytes-diff: 30 = 27 + j + attributes +
  listfile). Recursos iguales en dos pasadas.
- v23d `79bc857e…`, v23d-prueba `6e67366c…`; pJASS correcto, reextracción igual. **Validated**; sin jugar.
- ~~Hallazgo: `Maxmaso.mdx` pide `supply.blp`, que no está en el juego.~~ Corregido el 23/11: la ruta es la textura
  del juego `UI\Widgets\Console\Human\infocard-supply.blp`; el modelo la encuentra.

## v23e: tras jugar v23d (23/11/2026)

`scripts/v23e.py`, `enemigos_v23e.py`, `jefe_pres_v23e.py`, `mdx_v23e.py`, `hacer-v23e.sh`.

- El Caníbal pasa a la ronda 1 y el Peruano Obrero a la 2 (intercambian tier).
- Retratos de Peruano Obrero, Peruano Tanque, Peruana Sidosa y Matias: antes negros; ahora `*_Portrait.mdx` copiados.
- Matias y Maxmaso sin brillo de héroe (geosets con textura reemplazable 2 a alfa 0).
- Presentación del jefe encuadrada sólo con lo visible en Stand (sin brillo, vísceras, estelas ni piezas ocultas).
- Icono del jefe en su barra de vida (HealthJefe2..A) y su nombre debajo de la barra, con la imagen de la presentación.
- v23e `99b4fcfd…`, v23e-prueba `1c6d3554…`; pJASS correcto, reextracción igual. **Validated**; sin jugar.
- Por comprobar: posición del nombre bajo la barra (`-pres 2` en la prueba).

## v23f: Mutación Evo sin niveles y Tauren (23/11/2026)

`scripts/v23f.py` (sólo j), `hacer-v23f.sh`, `entrar-v23f.sh`, `entrar-v23f-prueba.sh`.

- Mutación Evo: cada mutación elegida entra completa (los 3 niveles de antes). En cada paso se eligen 2 de jefe, 2 de
  élite y 2 de unidad (anillo dorado en la primera; el recuento saca las 2 más votadas). Las de unidad también valen
  para élites y jefe; las de élite también para el jefe. Si sale una ya activa, se refuerza (×2…).
- 6 mutaciones nuevas de jefe (Amplificación, Coraza ancestral, Ira, Paso firme, Gigante, Tirano; ids 142-147) y 2
  de élite (Élite blindada, Élite regenerante; 148-149). Mut_V con 38 entradas.
- Tauren: el área jugable del script (`bj_mapInitialPlayableArea`, de `main`) llegaba sólo a Y 9728; la arena de la
  ciudad está en Y 12288..23040. `Cop_Dentro` era falso en toda la arena: la Embestida (Q) no avanzaba, la Roca (E) no
  botaba y el Bombardeo (R) no soltaba piedras. Ahora `main` termina con el área del w3i (X -13440..12032,
  Y -7296..24064). También corrige la aparición cercana de las oleadas (`DevWave_Libre`), Rs_Paso (Naruto),
  Jun_Dentro, Dcp_Lanzar y las ondas de Kurama (G2F_WAVE las mataba al entrar en la arena).
- Mejora del Tauren: el golpe final de la Embestida aturde 1 s; las piedras del Bombardeo ralentizan 1,2 s.
- v23f `c7d00eb5…`, v23f-prueba `f1b91329…`; pJASS correcto, reextracción igual, sólo cambian j, (attributes) y
  (listfile). **Validated**; sin jugar.
- Por comprobar: disposición del resultado de la votación (dos nombres y dos descripciones por columna); el panel de
  mutaciones activas guarda 10 por grupo y el de jefe ya tiene 13 posibles; la aparición cercana vuelve a actuar en la
  arena (antes no salía nunca).

## v23g: daño y alcance de los enemigos (23/11/2026)

`scripts/objetos_v23g.py` sobre los 29 enemigos (comunes, ne00–ne09, nj02–nj0A): daño medio a la mitad cambiando la
base (los dados quedan); alcance + 36 × selección × (1 − 1/escala) cuando la escala pasa de 1, adquisición al menos
alcance + 200. Ejemplos: nj02 100 → 397, nj08 600 → 898, ne08 100 → 174, ntrg 100 → 132. `Sup_Base` usa las medias
nuevas. Detalle en `work/titulo-devmission-20261026/v23g/objetos.txt`. Sin jugar.
