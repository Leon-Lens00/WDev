# Plan: HUD propio con márgenes finos (estilo diálogo y barras héroe/boss)

Fecha: 25/10/2026, America/Lima
Estado: planificado; calibración de la fase 0 terminada
Proyecto/base: `TerrainDev/dialogue-system`, mapa activo `TerrainDev-Dialogue.w3x` SHA-256 `94ca3ebf…3e81`
(build `20261023-140944-984700`), builder `build.py`
Alcance autorizado: diseñar el HUD propio y probarlo en copias (pedido del usuario del 25/10).
Promoverlo al mapa activo mediante el builder requiere el visto bueno del usuario sobre el diseño.

## Objetivo y aceptación

Petición del usuario: «diseñemos nuestro propio hud a estilo que está nuestro panel de diálogo y barra de
hero/boss, pero manteniendo esos márgenes para tener esa visión amplia fuera de adornos».

Aceptación:
1. Las franjas de consola siguen ocupando sólo lo que ocupa la interfaz de DevMission: ningún adorno sube al
   área de juego (y 57-747 a 1920×1080), y la zona de mundo visible no se reduce respecto al ensayo DevMission.
2. Los marcos usan el lenguaje visual del panel de diálogo y las barras: azul marino y granate, bordes
   angulares y biselados, filetes finos claros.
3. Se leen los elementos fijos del motor (menú, recursos, retrato e información de unidad, comandos, inventario
   y minimapa) y no quedan tapados ni descolocados.
4. El diálogo y las barras de héroe/boss siguen funcionando igual (prueba nativa SP 1920×1080).
5. El resultado entra por `build.py` (assets + `war3map.imp` + skin) y se puede revertir regenerando sin él.

## Restricciones y fuentes

- Classic 1.27b, sin APIs Frame/Blz. Las posiciones de los elementos de la consola las fija el motor; sólo se cambian
  las texturas mediante `war3mapSkin.txt` `[CustomSkin]`.
- Mapeo medido: [calibración](../../work/hud-calibracion-20261025/RESULTADO.md), corregido el 25/10
  (las capturas de las fases 0-1 se tomaron con el juego renderizando 1057 px de alto; ver la sección
  «Corrección»). Resumen a 1920×1080 real:
  - **Horizontal:** 1,2 px por texel; los tiles miden 512, 512, 512 y 64 texeles de ancho.
  - **Vertical:** 0,9 px por texel. Franja superior: filas 0-64 → y 0-58. Consola inferior: filas
    160-511 → y 763-1080.
  - **Filas sin dibujar:** las 65-159 nunca se dibujan.
  - **Hueco superior:** x 822-1100, y 0-36, negro y sin textura.
  - No hay franja negra fija abajo (era el área sin renderizar a 1057 px).
- Interfaz de DevMission y su contraste con el original:
  [ensayo](../../work/ui-skin-devmission-20261025/RESULTADO.md).
- El builder (`build.py:73-80`) importa todos los `.blp`/`.mdx` bajo `assets/` y añade su entrada en
  `war3map.imp`. **No** gestiona `war3mapSkin.txt`: la base sólo tiene secciones de editor
  (`[WorldEditStrings]`, `[WorldEditMisc]`, `[Terrain]`), que hay que conservar.
- Texturas BLP1 paletadas con alfa de 8 bits, potencia de dos y ≤512 por lado, con el mismo escritor que
  `tools/textures.py`.
- Paleta de los marcos (muestreada de `ui-studio/dist/assets/dialogue/frame-open-{blue,red}.png`):
  - Azul: `#01264f` y `#04315c`, con filete `#5f85a7` y sombra `#101a31`.
  - Granate: `#2d0a0d` y `#310e14`, con filete `#7c666e`.

## Decisiones y pendientes

| Decisión | Motivo | Origen |
|---|---|---|
| Mantener la geometría de DevMission: franja superior fina y consola inferior sin adornos que suban | Visión amplia | Usuario |
| Estilo del panel de diálogo y las barras | Coherencia visual | Usuario |
| Pintar sólo dentro de los rectángulos medidos; las filas 65-159 quedan vacías (transparentes) | El motor no las dibuja | Evidencia (calibración) |
| Consola inferior con un solo borde superior recto en y 846 (v3; la v2 usaba 812), de lado a lado; el minimapa queda dentro, sin bloque elevado | «Al mapa cortalo, que este de una sola recta todo de esa zona de abajo» | Usuario (25/10) |
| No pasar los bordes negros de DevMission: arriba y ≤ 39 (x < 822) e y ≤ 34 (desde x 822); abajo, desde y 846 | «debe ser al raz de los bordes negros de antes, no debe pasar de ahí la nueva IU» | Usuario (25/10), medido en la captura de DevMission |
| Ventana del retrato rectangular y transparente en x 497-714 desde y 870 (v4), como en DevMission | El retrato se dibuja detrás de la textura; el usuario pidió verlo completo | Usuario (25/10) + medición en DevMission |
| `war3mapMap.blp` como BLP1 JPEG con alfa (formato de DevMission), 256×256, con las filas que sobresalen transparentes (v5) | El paletado con alfa se ignora (v4); el JPEG con alfa sí se respeta. Sin explorar queda oscurecida ≈50 %; con visión de unidades se pinta de negro (v6); sólo sin niebla desaparece | Usuario (DevMission) + evidencia (v4/v5) |
| Candidato v8b: `war3mapMap.blp` entero negro con alfa 0, modificador `FOG_OF_WAR_MASKED` para los jugadores 0-11 + `FogEnable(false)` + `FogMaskEnable(true)` (temporizador de 0 s) y bandera 0x10 de `war3map.w3i` apagada | Es el método de DevMission; la franja queda transparente (v8b). Sin la bandera queda oscurecida (v8). La visión de unidades pinta negro en la franja | Usuario (26/10) + evidencia (v8/v8b) |
| Detrás del minimapa (x 23-357, y 820-1068) poner un fondo oscuro opaco y un marco alrededor | El minimapa se dibuja encima, semitransparente; si se deja transparente se ve su máscara con manchas verdes | Evidencia (fase 1) + agente |
| Iconos de recursos: los de Warcraft por defecto; se quitan `GoldIcon`, `LumberIcon`, `SupplyIcon`, `AllianceLumber` y `AllianceLumberDisabled` del skin | «Los de warcraft por defector» | Usuario (25/10) |
| Botones del menú superior y barra de experiencia en azul marino (`UpperMenuButtonTexture`, `SimpleXpBarBorder` → `HudMenuButton.blp`) | Con el negro de DevMission la barra de experiencia se veía como un hueco | Agente (v2); revisable |
| Conservar del skin de DevMission las demás claves que no son de consola (menú F10 negro con borde dorado, CLEAR) mientras no tengan diseño propio | Ya aceptadas en el ensayo | Agente; revisable |

## Fases

### Fase 0: calibración del mapeo de tiles

- Estado: hecha (Tested in map, SP 1920×1080).
- Evidencia: `work/hud-calibracion-20261025/` (RESULTADO.md, capturas 01-04, identity/closed).

### Fase 1: sonda de transparencia y minimapa

- Estado: hecha (Tested in map, SP 1920×1080). Resultados en
  [RESULTADO.md, fase 1](../../work/hud-calibracion-20261025/RESULTADO.md#fase-1-sonda-de-transparencia-y-minimapa-25102026);
  diagrama `alpha/05-zonas-hud-v2.png`. Encuadre fijo por la cámara de unidad; otros encuadres sin probar.
- Requiere: fase 0.
- Cambia: sólo una copia nueva, `work/hud-calibracion-20261025/` con su variante `TerrainDev-HudAlpha.w3x`.
- Trabajo: generar tiles con bandas alternas de alfa 0, 128 y 255 por grupos de filas 160-511 y columnas.
  También marcar con un color distinto la zona que ocupa el minimapa en T1.
- Verificación prevista: `wc3 play` sobre la copia. En la captura a 1920×1080, para cada banda transparente,
  determinar si se ve mundo o negro, y medir el rectángulo del minimapa.
- Éxito: un mapa fila a fila de dónde la transparencia deja ver el mundo, y las coordenadas del minimapa.
- Resultado observado:
  - Arriba, la transparencia deja ver el mundo.
  - Abajo deja ver el mundo sólo hasta y≈826 (fila ≈250); debajo hay negro puro.
  - El minimapa, en x 23-357 e y 803-1045, se dibuja encima de la textura (manchas verdes del terreno).
  - El retrato 3D se dibuja detrás de la textura.

### Fase 2: plantilla y diseño en UI Studio

- Estado: diseño hecho como generador Python sobre una copia, no como vista de UI Studio. Resultado en
  [hud-diseno-20261025/RESULTADO.md](../../work/hud-diseno-20261025/RESULTADO.md):
  - v1 (`scripts/hud_tiles.py`): con el mapeo de 1057 px; quedó ≈20 px baja y con un hueco negro. Descartada.
  - v2 (`scripts/hud_v2.py`): franja superior en dos barras biseladas azul/granate; consola con borde recto
    en y 812, cuerpo azul a la izquierda y granate a la derecha, paneles biselados para minimapa, unidad,
    inventario y comandos, y ventana transparente del retrato. Copia `TerrainDev-HudPropio-v2.w3x`,
    SHA-256 `1b7bb88e…251e0`. Tested in map (SP 1920×1080), con el diálogo abierto.
  - v3 (`scripts/hud_v3.py`): la v2 recortada al contorno de DevMission. Copia `TerrainDev-HudPropio-v3.w3x`,
    SHA-256 `6177344a…303ac9f`. Tested in map (SP, monitor 1, render de 1057 px) con el diálogo abierto.
  - v4 (`scripts/hud_v4.py`): retrato rectangular. Copia `TerrainDev-HudPropio-v4.w3x`, SHA-256 `ac62d88b…2ee7`.
    El minimapa transparente se probó y no tuvo efecto.
  - v5: `war3mapMap.blp` en JPEG con alfa (`scripts/minimap_v5.py`). Copia `TerrainDev-HudPropio-v5.w3x`,
    SHA-256 `6374a35b…e697d`. La franja sólo desaparece sin niebla; con visión de unidades se pinta de negro (v6) y sin explorar queda oscurecida.
    El builder no genera ese archivo: la fase 4 debe importarlo.
  - Pendiente: la aprobación del usuario. La vista en UI Studio queda opcional; el generador ya produce
    los tiles con la geometría exacta.
- Plan original de la fase:
- Requiere: fase 0 (la fase 1 refina las zonas transparentes).
- Cambia: `ui-studio/dist/` con una vista nueva, `hud.html`/`hud.js` (nombre por confirmar al implementar). Los
  diseños fuente van en `ui-studio/dist/assets/hud/`.
- Interfaces: el editor exporta 4 PNG RGBA con la geometría exacta de los tiles (512×512 ×3 y 64×512). Las
  coordenadas en pantalla se calculan con las fórmulas de la calibración.
- Trabajo:
  - Vista sobre la captura real `02-cuadricula-sin-barra.png`, con las zonas fijas del motor bloqueadas.
  - Capas para la franja superior (filas 0-64), las bandas inferiores (filas 160/208-511) y los cortes angulares.
  - Previsualización con capturas del juego sin cuadrícula.
- Propuesta visual inicial:
  - Franja superior en azul marino con un filete inferior claro y biseles a los lados del hueco central.
  - Consola inferior con base oscura y marcos angulares finos alrededor del minimapa, la información de unidad
    y los comandos.
  - Acento granate en el lado derecho, como la barra del boss.
  - Nada por encima de y≈748 salvo un filete de 2-3 px.
- Verificación prevista: revisión visual con el usuario sobre la previsualización. No es prueba en motor.
- Resultado observado: no ejecutado.

### Fase 3: generar los BLP del HUD

- Estado: pendiente.
- Requiere: fase 2 aprobada por el usuario. Los iconos ya están decididos (Warcraft por defecto). Los BLP de la v4 más el minimapa de la v5
  (`work/hud-diseno-20261025/v4/`, `v5/`) ya existen; esta fase pasa el generador a `tools/hud.py` y los copia a `assets/`.
- Cambia:
  - `TerrainDev/dialogue-system/tools/hud.py`, nuevo, que reutiliza el escritor de `textures.py`.
  - `assets/UI/Hud/HudTile01-04.blp`, más los iconos propios si se aprueban.
  - `evidence/hud.json` con los hashes.
- Verificación prevista: decodificar los BLP de vuelta a PNG, comparar el plano alfa y comprobar tamaños y mips.
- Resultado observado: no ejecutado.

### Fase 4: skin en el builder

- Estado: pendiente.
- Requiere: fase 3.
- Cambia: `build.py`, para generar `war3mapSkin.txt` con las secciones de la base más `[CustomSkin]`. Las claves
  se versionan en un archivo nuevo, `assets/hud-skin.ini` o similar, que por no ser `.blp`/`.mdx` no se importa
  solo.
- Interfaces y consumidores: `changes['war3mapSkin.txt']`. Las aserciones existentes de reextracción cubren el
  miembro nuevo. Sin cambios de script ni de objetos.
- Verificación prevista: el build completo, con el script sin cambios y pJASS; `mpq bytes-diff` contra el build
  anterior (sólo skin, imports y `war3map.imp`); reextraer la skin y comparar su hash.
- Resultado observado: no ejecutado.

### Fase 5: prueba nativa conjunta

- Estado: pendiente.
- Requiere: fase 4.
- Escenario: `wc3 play` de la salida del builder, SP 1920×1080, en el mismo perfil.
  - Capturas del HUD en reposo y con el diálogo abierto (`-dialogo`).
  - Barras de héroe y boss.
  - Menú F10 y confirmación de salida.
  - Selección de una unidad y de un edificio, para ver los comandos y la información.
  - Cierre con Win+Q → S.
- Éxito: se cumplen los criterios de aceptación 1-4 sobre las capturas.
- No cubre: otras resoluciones o relaciones de aspecto, LAN o multijugador, ni el guardado desde el editor.
- Resultado observado: no ejecutado.

## Continuidad

Diseño elegido (26/10): Tecno, en `work/hud-diseno-20261025/v10/tecno/` (copia vigente `TerrainDev-HudPropio-v11c-tecno.w3x`, sin comandos de prueba; diseño aprobado en v11b: v10c con inventario reencuadrado, barra de XP negra con relleno transparente y botonera en molde hexagonal (`tecno-molde`, fila superior abierta al borde), por decisión del usuario; sin comandos de prueba). Las cajas que deban coincidir con huecos del motor se dibujan en y_textura = y_pantalla / 0,979.
La fase 3 recibe además `HumanUI-TimeIndicatorA.mdx` + `HudCentre.blp`, porque el motor no dibuja la consola en el hueco del reloj.

Antes (v8b aprobada como base el 26/10): que el usuario apruebe la v8b como base (`work/hud-diseno-20261025/v8b/juego/`): v5 más la
máscara negra de DevMission. Si se aprueba, la fase 3 recibe además `v8/war3mapMap.blp`, `HudMask_Init` y la
bandera w3i 0x10 apagada. Después, fases 3 y 4: integrar en el builder. El mapa activo y `build.py` siguen sin cambios.

Aprobado por el usuario (26/10): Tecno v11b, con la botonera en molde y la fila superior abierta.
Trabajo posterior pedido por el usuario: iconos personalizados (habilidades y objetos) con un borde que armonice
con el HUD Tecno (cian/naranja, cortes a 45°). Debe respetar los BTN/DISBTN y PAS de 1.27b (64×64) y encajar en
las aberturas medidas de la botonera y del inventario.

Verificaciones pendientes:
- Las casillas de inventario: hechas en v10f (26/10).
- Revisar con la escala 0,979 el retrato y el panel de información.
- Otros encuadres de cámara.
- Cualquier resolución distinta de 1920×1080.

Al cerrar cada fase, actualizar este plan y
[ui-estado.md](../traspasos/ui-estado.md).
