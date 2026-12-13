# Selección de personaje con la cámara horizontal (v33r)

Escrita por `scripts/v33r.py`. Los modelos salen de `scripts/seleccion_v33r.py` y los objetos de `objetos_v33r.py`.

## Cámara y paso de pantalla a mundo

- Cámara: ancla 'dumi' en (Sel_CX 3600, Sel_HY 10500) con `SetCameraTargetController`. Distancia 800, ángulo 360,
  giro 90, roll 0, fov 70, ZOFFSET 117, FARZ 5000; un reloj de 0,03 s los repite.
- Ojo: (CX, HY − 800, suelo + 117).
- Un píxel de la maqueta 1920×1080 (centro 961, 432.323669) a r delante del ojo:
  - `Sel_PX` = EX + (px − 961)·(0.544/718.18930543)·r;
  - `Sel_PZ` = EZ + (432.323669 − py)·(0.302/387.73819261)·r;
  - Y = EY + r.
- Profundidades:
  - interfaz fija a 150 (con el ojo a 117, más allá de ~232 lo de abajo de la pantalla queda bajo el suelo);
  - piezas por jugador más cerca, para que se dibujen encima: retrato 110, resalte 120, marca 125;
  - personajes a 800 (pies en py ≈ 620);
  - telón a 1600.

- Al abrir hay que quitar el filtro negro del arranque (`Title_Black` en `main`): `DisplayCineFilter(false)`.
  v33r no lo hacía y se veía todo negro (v33s). Al cerrar se vuelve a poner antes de `Inicio_Entrar`.

## Piezas

- Modelos de pantalla:
  - 'usP0' (SelPantalla.mdx) y 'usF0' (SelFondo.mdx) son copias de 'uidb' con billboard;
  - se escalan a KX·r y se crean con `Sel_Modelo`.
- Piezas de cada jugador:
  - se crean con `Sel_Pieza` (Title_Pic + `UI_HT 4 = p+1`);
  - Hud_Loc las deja a escala 0 en los demás clientes, así que Title_Show/Esc_Pon siguen sincronizados.
- Clics: placas verticales con TitleHit.blp (SelHitCelda/SelHitListo), una trackable por jugador con ruta local.
  - Datos en Sel_HT: 0 = jugador; 1 = celda (0-8 personajes, 9 Azar, 10 LISTO).
- Textos: 16 texttags (`Sel_TxPon`, fórmula de Tx_At y tamaño ×150/400×Sel_TxF).
  - 0 reloj; 1 título; 2 LISTO; 3-7 datos (bloque local); 8+ nombres por hueco.

## Cierre (Sel_Cerrar)

1. Fija lo elegido sin LISTO si nadie lo fijó.
2. Al resto le da `Ent_Libre`.
3. Borra todo y devuelve la hora.
4. Llama a `Inicio_Entrar`.

`Hero_Icon[0..8]` se rellena en `Sel_Abrir`: sin eso `Ent_Libre` devuelve -1.

## Personaje nuevo

Añadir su id, su nombre y su icono DT en `Sel_Abrir`. Añadir su BTN y una celda en SelPantalla (`seleccion_v33r.py`,
lista de iconos), y mover Azar y LISTO si no caben. Revisar `Sel_Azar` y los bucles `k > 8`.

## Ajustes de v33t (tras la primera prueba)

- La consola de 1.27b tapa desde ~828 de 1080: nada clicable por debajo de ~810.
- Los texttags se ven del mismo tamaño a cualquier distancia: no escalarlos con r.
- Retrato: los de la charla (`Lst_RetId`, billboard, pared de 27 × 21,4 a escala 1) sirven con esta cámara.
  - A 140 con escala 248·KZ·140/21,4 mide ~322 × 248 px.
  - Marco 'uidb' con CellFrame a 130 delante.
  - Dueño local con UI_HT 4.
- Al quitar piezas de dueño local borrar `UI_HT 4` (`Sel_Quitar`).

## Ajustes de v33u

- SupCaja (512 × 64) sólo sirve estirada en cajas apaisadas; en otras, 9 piezas (`caja9`, margen 8 téxeles a 2,34 px).
- Lo que deba tapar un retrato tiene que ir en otra unidad mucho más cerca. Un marco a 130 contra el retrato a 140 quedaba
  atravesado. A 60 del ojo el marco 'usM0' no se veía (probable recorte cercano); en v33v va a 110 con
  material Transparent. Usar `-selmarco N` para probar. Escala KX·r y centrado en la vista (`Sel_Modelo`).
- v33w: el marco a 110 sí se ve. Algunos retratos (Lob, Shinigami) salen ~8 % de su pared en la secuencia de reposo:
  retrato a 209 px dentro de un hueco de 274 × 202, con banda de 22 px. Ajustar con `-selret N`.
- v33x: hora de la selección 19 (Leon). El Fénix (modelo de volador en unidad de tierra) se sube a 130 con Amrf.
- v33y: suelo y telón negros (telón a 1950, suelo 3400 × 2000).
  - Fondo: nebulosa de la tienda girada con `mdx_rotar_eje.py` ('usN0', 1550, ×1,3).
  - Portal: BlueShimmeringPortal ('usG0', 1250, ×0,9, sobre el suelo), con birth al abrir.
  - Al cerrar: personajes al portal a 350/s, fundido a negro de 0,6 s y `Sel_Fin`.
  - Un modelo con extensión en profundidad (la nebulosa, de 8 a 230 tras girarla) va delante del telón.

## v33z: vuelo y menú de escenarios

- La cámara de la selección va por variables (`Sel_CamD`, `Sel_CamZ`, `Sel_CamDur`). Con `Sel_CamDur` 0,03 y
  `SetUnitFlyHeight` con velocidad = salto/0,03 el movimiento por ticks se ve suave.
- Walk por índice (`SetUnitAnimationByIndex`) repetido a la duración de la secuencia, leída del bloque SEQS del MDX.
- Lo que deba quedar centrado tras subir y alejarse se calcula para el ojo final. Ojo del menú: 1280 detrás del ancla,
  1117 sobre el suelo. Las placas de clic llevan esa altura de ojo (`placa(..., ojo)` en `seleccion_v33z.py`).
- La altura de vuelo no puede ser negativa: lo que empieza en el suelo (nebulosa, portal) sube menos o más que la
  cámara según dónde deba acabar en pantalla.
- Tamaño del portal: su arco sube 495·s sobre el suelo y el ojo está a 117. A 1650 cabe hasta ~1,3 antes de tocar la
  barra superior. Más grande exige subir el ojo.
- Piezas del menú para todos: `Title_Pic` + `Sel_Mover`, sin `UI_HT 4`. Al quitarlas, `FlushChildHashtable(Title_HT)`.
- Los trackables no se pueden quitar: las placas del menú se crean una vez por anfitrión y se reutilizan.
- Para tomar la cámara en partida: bandera en la condición de `ConversationUI___FollowCamera` (`Men_Cam`), ancla con
  `SetCameraTargetController` y `ResetToGameCamera(0)` al quitarla.
- v34a: un modelo girado +90° sobre X (`mdx_rotar_eje.py`) mira a −Y con orientación 0. `Sel_Modelo` crea a 270 (válido
  para modelos hechos en el plano YZ, como el portal), así que estos van con `Sel_ModF = 0`. De canto se ven franjas que
  se alejan a un lado.
- Medir los modelos por sus vértices antes de encuadrar. BlueShimmeringPortal: aro de radio ~209 con el centro a ~210
  sobre el origen y brillo hasta ~313.
- v34b: en modelos con capas a distinta profundidad (la nebulosa, de +8 a −230 por unidad de escala), la escala se
  calcula para la capa más lejana: r = r0 + 230·s. A 2910 del ojo hace falta s ≥ ~2,5.
- v34c: la niebla del terreno del mapa (amarilla, desde 1700) tiñe también modelos lejanos. En escenas con cámara
  propia, niebla negra desde 6000 al abrir y, al cerrar, la de Storm (`s__Storm__TStorm_TempTF_*`), como `Ivan_Planeta`.
- El suelo tiene que pasar del telón: si acaba antes, en el horizonte se ve una raya de terreno.
- v34d: un modelo que se mueve deja rastro si sus PRE2 no llevan ModelSpace (0x80000; las banderas del nodo están a +96
  del inicio del emisor). Las cintas (RIBB) siempre dejan estela: para moverlo, cambiar a una copia con emisión 0 en las
  cintas (+32 tras el nodo) y volver a la original al pararse.
- v34e: al elegir mundo, los efectos de `Boss_Efectos` (rayo 'ubs1', llamarada 'ubs2', chispas 'ubs3' a 0,6 s) y el
  sonido SecodIntoEfect alrededor de `Men_Esfera`. Antes de reutilizar algo antiguo, comprobar que su modelo y su
  sonido siguen en el mapa: la limpieza de la v32n quitó BossSpark y el sonido. La lista interna del mapa no basta:
  BossSoulBeam no salía en ella y sí estaba.
- v34f: si la cámara sigue a un modelo que sube, la altura de la cámara debe ir al centro del modelo (origen + vuelo +
  radio × escala), no a la del ojo + vuelo. Si no, el modelo sale descentrado y parece desacompasado.
- v34g: la selección está en alto (personajes con Amrf a 760; suelo, aros y placas con +760 en el modelo; ojo a 877)
  para no subir la cámara: al menú sólo hay alejamiento y la cámara se ajusta al centro del portal (1117). Los
  efectos de la antigua selección de jefes salen al preseleccionar, girados con `mdx_rotar_eje.py` (unidades 'usB1-3').
  Los modelos hechos para la cámara cenital miran a +Z: hay que girarlos para la cámara horizontal.
- v34h: el suelo negro se queda en el terreno; sólo personajes, portal y placas de clic van en alto. Sin aro bajo el
  personaje. Salida a 630/s con Walk a 1,8. Para ver la selección con 8 jugadores: `v34h.py --prueba8`.
- v34i: para entrar en el portal se mueve el ancla de la cámara (SetCameraTargetController sobre `Sel_Ancla`) y se
  baja la distancia a la vez. El fundido termina en el punto máximo y después viene `Men_Fin`. Esfera de 480 px.
- v34j: para deslizar la interfaz, el panel fijo se parte en modelos con el mismo origen (`SelPantI/A/R`). Cada pieza
  o texto guarda su sitio en píxeles (`Sel_MoverD`, `Sel_TxRe`), y un desplazamiento por grupo (izquierda, abajo,
  arriba) se suma al recolocar. Fuera de la selección los desplazamientos valen 0, así que el menú no cambia.
  - Las placas de clic no se mueven: se bloquean durante la entrada (`Sel_Intro`).
  - Portal en negro con `ShimmeringPortalBirth.wav` (War3x), al ritmo de su Birth (9,3 s).
  - Nebulosa: para que una de capas encaje sin bordes, se juntan sus capas en profundidad. Basta una escala fija en
    el ayudante del giro (`nebula_v34j.py`); sólo bajar la escala deja bordes.
  - Aparición del menú: piel de hueco, piel blanca y luego icono, con `Title_Skin` sobre la misma pieza.
- v34k: no cambiar la piel de una misma pieza varias veces seguidas. `UserInterface_ApplySkin` da la orden
  «grabtree» y la siguiente la pisa: en v34j, 8 de 12 hexágonos se quedaron sin icono. Hay que usar una pieza por
  aspecto (icono, blanco, velo) con su piel fija, y mostrarlas u ocultarlas con `Title_Show`.
  - Un sonido corto repetido más rápido que su duración necesita varias copias que se turnen. StopSound + StartSound
    sobre la misma se salta golpes.
- v34m: al volver al menú tras un mapa (`Men_Volver`) el portal sale ya en «stand», sin Birth. La Birth con sonido
  sólo queda en la entrada de la partida (`Sel_IntroTic`).
- v34n: música del menú de Reign of Chaos (`Mnu_Musica`, war3.mpq `Sound\Music\mp3Music\Mainscreen.mp3`, bucle,
  volumen 127) desde `Sel_Abrir` hasta el negro de entrada al mapa (`Men_Entrar`/`Men_Negro`/`Men_Fin`); vuelve en
  `Men_Volver`.
