# Cliffs propios con doodads en Classic 1.27b

El motor sólo admite dos tipos de cliff por mapa. El método consiste en vaciar las piezas del motor y redibujar
cada celda de cliff con doodads importados. Así cada bioma puede llevar sus propios modelos.

**Estado:**

- Probado en el juego el 23/11/2026, por el usuario, sobre Swamped Temple 3.0 completo: las piezas originales
  redibujadas así se veían como el original.
- Primera prueba con bloques 4×4: aceptada. El usuario no informó parches negros ni tramos desplazados, aunque
  no se revisó cada borde con capturas.
- Mismo día, en `pattack130.w3x` (tileset Ciudad, CYdi/CYsq, 174 celdas, 25 bloques): cliffs «de maravilla»
  según el usuario.
- Sin prueba de multijugador ni de rendimiento medido.

**Herramientas:** `Proyect/TerrainDev/labs/cliffs/`.

- `cliffs_doodads.cjs`: genera los bloques y las piezas vaciadas.
- `cliffs_objetos.py`: escribe w3d, doo e imp.
- `cliffs_zona.py`: zona plana de pruebas.
- `cliffs_kit.cjs`: kit de 3 piezas.

**Mapas de referencia:** `TerrainDev/maps/work/`.

- `swamped-pruebas-20261123/SwampedTemple-cliffs4.w3x`: el mapa aceptado.
- `cliffs-proto-20261123/`: el kit de 3 piezas.

## Regla del motor (mdx-m3-viewer `w3x/map.js` y `shaders/cliffs.vert`)

- **Qué celda es cliff:** la celda (x, y) es cliff si sus 4 esquinas tienen capas distintas. No cuentan las
  celdas del borde del mapa. Las celdas con bandera de rampa usan `CliffTrans`/`CityCliffTrans`. El método aún
  no las cubre y quedan nativas.
- **Forma de la pieza:** base = mínima de las 4 capas. La forma son 4 letras, `65 + capa - base`, en orden bl,
  tl, tr, br.
- **Modelo:** `Doodads\Terrain\<dir>\<dir><FORMA><var>.mdx`, con var = mín(variación de cliff de la esquina,
  la mayor que exista).
- **Posición:** ((x+1)·128 + ox, y·128 + oy, (base−2)·128). Los vértices de la pieza ocupan x ∈ [−128, 0] e
  y ∈ [0, 128].
- **Altura de cada vértice:** se le suma la mezcla bilineal de la altura del suelo de las 4 esquinas,
  (raw − 8192)/4. Con s = −vx/128 y t = vy/128: bottom = mix(br, bl, s), top = mix(tr, tl, s) y
  z += mix(bottom, top, t). Hay que hornearlo en el modelo, porque el 42 % de las celdas de Swamped no son
  planas.
- **Suelo:** el motor no dibuja suelo bajo las celdas de cliff; la pieza trae su parte plana. Si un doodad
  falta, se ve **negro**.
- **cliffTexture 15** se trata como 1.
- **Tipo de cliff:** cada índice de la lista de cliffs del w3e se busca en `TerrainArt\CliffTypes.slk` (copia de
  War3x). De ahí salen la carpeta de modelos (`cliffModelDir`: `Cliffs` o `CityCliffs`) y la textura (`texDir`,
  `texFile`). El generador lo lee solo.
- **Textura por tileset:** si existe `ReplaceableTextures\Cliff\<tileset>_Cliff0/1.blp` (prefijos A B C D F G N Q
  V W X Y), el juego usa esa. Lordaeron Verano (L) y Ruinas (Z) usan `Cliff0/1.blp` sin prefijo. Confirmado en
  el juego con Ciudad (`Y_`) en pattack y con Ruinas en Swamped.
- **Escalón máximo:** no hay piezas para saltos de 3 o más capas. Al editar capas, limitar la diferencia entre
  esquinas vecinas a 2.

## Ocultar el cliff nativo

- **Cómo:** importar con la misma ruta cada `Doodads\Terrain\Cliffs\*` y `CityCliffs\*` con `geosets = []`.
  Son 205 archivos. Las celdas conservan altura y pathing.
- **Qué no sirve:** una textura transparente. La textura del cliff es opaca y la capa usa filtro 0.

## Bloques y desaparición (ajuste aceptado)

- **Bloques:** juntar las celdas en un modelo por bloque, con una geoset por textura y el máximo de vértices por
  geoset por debajo de 65536.
- **Doodad base:** `ZPsh`, ids `Y9xx`.
- **Campos del doodad:** dfil `.mdl`, dvar 1, dvis 10000, dshd 0, dshf 1, dmap/dmar/dfxr 0, dmis/dmas 1,
  dcpr 0, dptx none, dsel 0, donc 1.
- **En el doo:** flags 2, Z absoluta, ángulo 0, escala 1.
- **Desaparición:** con bloques de 16×16 celdas, partes del mapa se veían negras según la cámara, aunque las
  extensiones del modelo eran correctas (±900, boundsRadius 1469). `visRadius` no es la causa: casi todos los
  doodads del juego, la taberna incluida, usan 50.
- **Conclusión:** el juego deja de dibujar el doodad cuando su **origen** sale de la vista. Es una deducción de
  lo observado, no de leer el motor.
- **Ajuste aceptado:**
  - bloques de **4×4 celdas** (`CLIFF_CHUNK`, por defecto 4);
  - origen a ≤ 2 celdas del centro del bloque;
  - preferir una esquina cuyas 4 celdas vecinas tengan la misma capa, y si no hay, la esquina más cercana a su
    propia altura (`flat: false` en placements).
- **Resultado en Swamped:** 264 doodads, alcance mediano de 462 y máximo de 724 desde el origen. Si quedara un
  borde negro, bajar a 2×2.

## Partes planas, luz y kit de 3 piezas

- **Luz:** el doodad se ilumina con la luz de unidades, no con la del terreno. Los suelos de las piezas salen
  algo más oscuros que el terreno de alrededor, igual en piezas nativas que propias.
  - Opción pendiente: capa unshaded con tinte de geoset, calibrado con franjas de prueba. No se oscurecería de
    noche.
- **Mezclar juegos de piezas:** muros de ciudad sobre suelos naturales dejan huecos negros, porque las huellas
  no coinciden. El muro y su suelo deben salir del mismo juego de piezas.
- **Kit de 3 piezas** (muro recto, esquina exterior y esquina interior), girado de 90 en 90:
  - cubre toda celda de un nivel; la diagonal se resuelve con dos esquinas exteriores;
  - empalma si todas cruzan el borde de la celda con el mismo perfil: pie a 64 de la esquina baja, cresta 24
    más adentro y sin relieve en el borde;
  - el suelo usa el tile del terreno: celda (4, 0) en texturas extendidas de 512×256 y (0, 0) en las de 256.
- **Texturas:** `N_Cliff1` es hielo, no roca nevada.

## Prueba

- **Paquete:** empaquetar con `wc3ctl mpq add` sobre una copia; nunca sobre el original. Después ejecutar
  `mpq verify` y `doodad list`.
- **Mapas protegidos** (archivos sin nombre, un bloque ilegible): `mpq add` reconstruye el contenedor. En pattack se
  perdieron algunos modelos y texturas importados sin nombre, aunque los cliffs salieron bien. Sirve para probar
  cliffs; no para entregar ese mapa. Para conservar todo, habría que recuperar los nombres antes
  (`mpq name-recover`).
- **Comparación:** preparar un mapa base sin cambios de cliff para comparar.
- **Mapa limpio de pruebas:** quitar la inicialización melee, apagar la niebla y la máscara, y fijar la
  cámara a distancia 3000 y FARZ 12000, con `-cam N`.
- **Qué mirar en el juego:** muros y suelos desplazados, parches negros al llevar los cliffs al borde de la
  pantalla (sobre todo el de arriba) y la diferencia de luz.
