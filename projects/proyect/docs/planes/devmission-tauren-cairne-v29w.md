# Dev Mission v29w: Tauren y Cairne al nivel de los personajes nuevos

Objetivo Warcraft III Classic 1.27b (JASS). Base: v29v (d2ad5cd3…, prueba ebf935b2…). Carpeta
`Proyect/work/titulo-devmission-20261026/`.

## Pedido (01/12/2026)

Leon pidió evaluar Tauren y Cairne frente a los personajes nuevos (Fénix, Invoker, Lob…) y luego: "aplicalas, con la R
de Cairne no aplique deformacion de terreno, sus espiritus adicional al golpear el centro podrian volar bien alto, para
luego caer todos en un intervalo corto y causar mas dania al centro".

Interpretación: la deformación de terreno sólo estaba propuesta para la R del Tauren, y los espíritus que golpean el
centro también son de esa R. Se aplicó así: ninguna técnica deforma terreno, y en la R del Tauren los 4 espíritus suben
y caen juntos. Si Leon se refería a otra cosa de Cairne, se ajusta en la siguiente.

## Cambios

### Tauren: Fisuras

- Fisura (pieza tipo 21, `Cop_Fisura`): grieta de un punto a otro que dura 6 s. Cada segundo daña a 90 de la línea y
  frena 1 s. Se ve con BarrensFissure0/1 (sin luces) en piezas `dumi`, una cada ~280 (lista `Fsv_*`, tope 160).
  Como mucho 40 fisuras a la vez (`Fis_Cuenta`).
- Q: la carga lanza por el aire a quien toca (`Cop_oAire`, `Cop_Elevar`: Amrf, 300 de alto 0,6 s) y deja una fisura
  (80/s) desde el origen. El pisotón final también lanza por el aire.
- W: al caer, el tótem abre 3 fisuras de 450 alrededor (50/s).
- E "Salto sísmico" (antes "Lanzar roca", que ya era una copia que bota): cada bote deja una fisura (60/s). El último
  abre 4 ondas en cruz (tipo 23, ShockwaveMissile, 240 a 150, apartan), que dejan fisuras.
- R "Terremoto ancestral" (antes Bombardeo), 10 s en 1500:
  - estallan las fisuras del jugador (`Cop_Erupcion`: 400 a 120 de la línea, aturde 1 s, por el aire);
  - sello de Ivan en naranja; caen rocas cada 0,27 s (tipo 25, 250 a 220, aturden 0,5 s);
  - ruido de cámara para los jugadores a menos de 2500 (`CameraSetEQNoiseForPlayer`, sólo visual);
  - los 4 espíritus golpean el centro como antes. Después suben a 1800 y caen juntos a 120 del centro entre los pasos
    265 y 280: 1350 en su área ×1,3, aturden 1,5 s;
  - al paso 282, un Tauren gigante (×5) cae del cielo: 3500 en todo el área, aturde 2 s, por el aire, y abre 8 fisuras
    radiales de 200/s.
- Pasiva: los espíritus de la pasiva siguen como antes (Rest 0, no suben).

### Cairne: Carga ancestral

- Cada golpe de técnica de Cairne (`Cop_Area`, rayos y cadenas) carga al enemigo: +1, o +2 si lleva la Marca
  (`Cop_Marcados`). Con 4 cargas le cae un rayo del cielo: 300 × factor, aturde 0,5 s. Las cargas caducan a 6 s sin
  golpes. Lista `Car_*`, tope 128.
- W: cada rayo del tótem salta a 2 enemigos más a 400 (60 % y 48 % del rayo; `Cop_Cadena`).
- R "Estampida de los ancestros", 10 s (antes 8) en 1500:
  - sello de Ivan en azul; los 4 tótems que giran duran 10 s;
  - 3 estampidas de 12 kodos fantasma ('okod' con Aloc) desde el centro, a los pasos 15, 115 y 215: corren 1500,
    350 a 150 una vez cada uno, apartan;
  - tormenta: un rayo cada 0,18 s en un punto al azar (200 a 180);
  - al final, 8 rayos al centro: 2000 en todo el área, aturde 1,5 s.

### Textos

Hab_Nom/Hab_L de 63, 65, 67, 68, 70, 71 y 73; líneas 558-559 de la pasiva del Tauren explican las fisuras; Cua_Nom 63 y
68; w3a ATb1-ATb4 y ACb4-ACb6 (`objetos_v29w.py`). La R del Tauren ya no habla de "rocas en espiral" ni la de Cairne de
"kodos en círculo".

## Fuentes y mapas

- `scripts/v29w.py`, `objetos_v29w.py`, `hacer-v29w.sh`, `entrar-v29w.sh`, `entrar-v29w-prueba.sh`.
- Registros de la prueba (`lat/v29w-1.txt`): "taur terremoto fisuras=N Cop_N=…" y "cai estampida Cop_N=…".
- v29w b2d87ad3682d69a8102a2981689f58645cd15d89351e8417fe90bb573893aac1
- v29w-prueba aa04b13b89390615d921438fa0168b825bf63fcfe37466d4241d3372e6014ec4
- Comprobado: pJASS correcto en las dos y en dos pasadas iguales; reextracción del j, w3a y wts por hash; bytes-diff
  sólo j, w3a y wts; verify 1687 legibles. **Validated**; sin jugar.

## Sin comprobar

- Que BarrensFissure se vea bien sobre una pieza `dumi` y a qué escala. Que los kodos 'okod' neutrales con Aloc corran
  con "walk" sin atascarse.
- Que el ruido de cámara se note sin marear, y que el Tauren gigante ×5 caiga bien desde 2400.
- Daño: la R del Tauren sube bastante en el centro (4 × 1350 + 3500 + rocas + estallidos, todo × factor). La Carga de
  Cairne y las cadenas añaden daño a todas sus técnicas. Calibrar al jugar.

## v29x: temblor sin descuadrar la interfaz (01/12/2026)

- Leon: "la R del tauren y otros shake hay que ajustar para que no deforme la interfaz".
- Causa: el ruido nativo de cámara (`CameraSetEQNoiseForPlayer`) mueve la cámara real. La interfaz se proyecta desde
  la cámara lógica de FollowCamera, así que queda descuadrada. Quedaban 2 usos: la R del Tauren (v29w) y la R de Ivan
  (`Ivan_Ruido`, 13).
- Los dos pasan al temblor por script de Yetix (`Sacude_Mag` + `Ytx_SacFin`): FollowCamera mueve la cámara lógica y la
  interfaz va con ella. Nueva `Cop_Temblor`, copia de `Ytx_Temblor` delante de las copias.
- Tauren R: 3 durante 9 s a quien tenga el héroe a menos de 2500; 7 cuando caen los espíritus y 12 con el Tauren
  gigante. Ivan R: 8 mientras dura (tope de seguridad 30 s).
- Ya no queda ruido nativo de cámara en el j (lo comprueba v29x.py).
- Fuentes `scripts/v29x.py`, `hacer-v29x.sh`, `entrar-v29x(-prueba).sh`. Mapas: v29x
  b1a69545513b6f2560a106016fb823bbd3d805bca44255e9d0325650352fc135, v29x-prueba
  a20afc50b442ebca3bffe4d544c536e3b111d0a443ab942311690b0f39be497f. **Validated** (pJASS, reextracción, bytes-diff j
  y wts, verify); sin jugar.
