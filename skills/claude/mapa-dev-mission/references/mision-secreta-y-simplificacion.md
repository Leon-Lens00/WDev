# Misión Secreta y juego simplificado (v33o)

Desde v33o (07/12/2026) el mapa se simplifica. Los sistemas se apagan con interruptores, sin borrar su código, para
poder volver a usarlos de otra forma. Están en el j como globales (`scripts/v33o.py`):

| Interruptor | Qué apaga | Dónde actúa |
|---|---|---|
| `V33o_SinBotin` | cristales, muestras de Evo y runas de curación de los enemigos | `Bolsa_Muerte`, `Cur_Muere` |
| `Luz_Infinita` | la batería que baja con el jefe y la luz del jefe | `Luz_JefeEmpieza` |
| `Arm_SoloBasico` | armas que no sean el rifle, libro V, F/G, arma nueva por mapa, sobrecarga y carta Cargador extra | `Arm_Botones`, `Arm_Libro`, `ArmC_Efecto`, `Etapa_Subir`, disparo (`Sob_Calor`), `Arm_Hud`, `Rush_ArmCartas` |
| `Tec_Sin` | técnicas Q W E R, pasivas al impactar, escudo de Ivan y cartas de técnicas | `Tec_Empezar`, `Don_Botones`, `Prc_Golpe`, `Game_Cuerpo`, `Rush_TecCartas` |

## Misión Secreta

Se rescatan 10 supervivientes en cada mapa. Por dentro es la vieja «misión larga» (`Mis_LargaProg`, `Mis_LargaMeta`
y `Mis_LargaRes`), con las piezas del rescate (`Res_*`).

- `Mis_Empezar` sigue llamándose en cada wave. Con `Mis_Ola <= 1` reinicia la misión del mapa. Deja `Mis_Tipo` en 1
  (rescate) todo el mapa, así que `Mis_Tic` rescata en cualquier momento.
- `Res_Crear10(m)`: primero los puntos de tienda (`DevTienda_X/Y`, `Esc_TiendaN[Esc_Elegido]`), en orden al azar.
  Después, puntos de oleada al azar (`DevWave_MarcaX/Y`), separados al menos 300 y con un máximo de 300 intentos.
  Guarda las posiciones en `Obj_X/Obj_Y`. Los arrays `Res_*` llegan hasta el índice 11 (`Res_Limpiar`).
- Cambio de tramo (VP, Torre): `Ola_Seguir` cambia de tramo antes de `Mis_Empezar`. Si `Res_Tramo != Tramo`, crea
  en el tramo nuevo los que falten.
- `Res_Avanza` lleva el progreso y llama a `Res_Evento` con los 10. **`Res_Evento` es el enganche del evento que
  falta por diseñar.**
- No hay indicador: `Res_Poner` ya no atiende el tipo 1.
- `Mis_Fin` cierra la misión en la última wave del mapa (`Mis_Ola >= Ola_Max()`) y llama a `Lar_Mapa`.
- Estrellas en `Punt_*`: `min(3, rescatados * 3 / 10)`.

## Cuadro único (MisCuadro.mdx)

- `scripts/cuadro_v33o.py` usa el motor de `cuadros_v32k.py` y conserva las 39 secuencias, así que `Mis_Hud` elige
  el índice igual que antes.
- El modelo tiene un solo cuadro con un solo hueso, sin pose de premio. Grande en (960, 335) y pequeño en (1740, 75).
  En el j, `bx` del cuadro k 0 es 960. Ya no baja a y 120 con el premio, y `vis` no depende de `Premio_Vis`.
- Grande sólo mientras dura `Mis_Previa()` en la wave 1 del mapa.
- Icono `ReplaceableTextures\CommandButtons\BTNSelectHeroOn.blp`: el «?» rojo del juego, en war3.mpq.
  `BTNSelectHeroOff` es el mismo «?» sobre fondo azul.
- Buscar iconos del juego: `scripts/mpqhash.py` (`Mpq(...).find(nombre)`) comprueba si existe un nombre.
  Para verlo, extraer con el parser MPQ de mdx-m3-viewer y decodificar el BLP con war3-model; el script de ejemplo está
  en `scripts/icono_juego.cjs`.

## Lo que falló al hacerlo

- `Luz_JefeFin` está declarada después de `Luz_JefeEmpieza`: pJASS da «Undeclared function». Basta con un `return`.
- Un anclaje con texto UTF-8 (por ejemplo «maldición») sólo coincide si pasa por `U()`, porque el j es latin-1.

## v33p: waves, tres jefes y final directo

Parche `scripts/v33p.py`. Ayudantes nuevos:
- `en_funcion`, que cambia texto sólo dentro de una función;
- `antes_de` y `despues_de`, que insertan junto a una función.

**Cuántas waves y jefes.**
- `Ola_Max()` da las waves por mapa y `Jefe_NJ()` los jefes por wave.
- El jefe i de la tabla es `Jefe_K(i)`: la wave w tiene los índices `NJ*(w-1)` a `NJ*(w-1)+NJ-1`.
- `Jefe_Cod` tiene 6 o 9 cifras, y `Jefe_K` empieza en `d = 10^(cifras-1)`.
- `JefePres_Ronda` sigue en pasos de 2 por wave, a propósito: así `Ola_W`, `Tramo_Toca`, el título y `Chr_Ola` no
  cambian.

**Para cambiar el número de jefes por wave hay que tocar:**
- la creación de puertas, en el bloque Rush de `DevWave_Slots`;
- la ventana de `s__Wave_killGatePassed`;
- `Ola_SeguirYa` (`Jefe_Pend -= NJ`) y `Ola_Siguiente` (`Jefe_Pend <= NJ`);
- `DevJefe_Muere` (`>= NJ`);
- `DevJefe_Aparece`, que decide el papel por el tipo;
- `JefePres_Empezar`, `JefePres_PreTic` y `Raza_JefeVisto`.

**Jefe C.**
- Variables: `DevJefeC` y `DevJefeC_Icono`.
- Funciones: `DevJefeC_Limpiar`, `DevJefeC_Poner` (copia textual de la de B) y la limpieza en `DevJefe_Mirar`.
- En la presentación ocupa la pieza `b + 8` y el efecto `24 + p`; `JefePres_Fin` recorre hasta 36. El nombre va en
  `JefePres_UI[24 + p]`.

**Final y cuadro de puntuación.**
- `Ronda_AlTerminar` llama a `Mis_Fin` en lugar de `Ola_Premiar`.
- `Punt_SinEst` quita estrellas, perdidos y cuadros de misión (`PuntM_Ini = 1000000`) y el premio del MVP.
- `V33p_SinMapa` apaga `Etapa_Subir` y `Lar_Mapa`.

**Disparo básico del color del jugador.** En `Arm_Tiro`, tras `Arm_Bala`, se cambian `Arm_BalaModelo` y
`Arm_BalaLigera` cuando la categoría es 2 (`s__RapidBolt_modelOf(color, SHOTS_II)` y
`BalaLigera\Fus_<color>.mdx`).

**Lo que se encontró.** Escenarios que cambian de raza en un tramo (Santuario): las puertas de jefes y
`DevWave_Tipo` se montan al empezar el mapa con la raza de entonces. Hay que reescribir `s__WaveSlot_unitId` y
`aiProfileId` de las puertas pendientes, `DevWave_Tipo`, `DevWave_Perfil` y `JefePres_Raza` (`Tramo_Rehacer`).

**Lo que falló al hacerlo.** En zsh, `$PJ` con varias palabras no se separa: ejecutar pJASS dentro de `bash -c`.

## v33q: los 3 jefes llaman refuerzos y abren portales

**Copias por jefe.** `scripts/v33q.py` (`clon`) copia `DevJefeB_Llamar` y `DevJefeB_Aplicar` por texto para A y C.
Al copiar se cambian:
- el jefe, `_Fx`, `_Carga`, `_Reloj` y `_Llamadas`;
- `_Vivo` pasa a `_VivoR`, porque A ya tenía `DevJefe_Vivo`;
- los grupos 800, 850 y 880.

**Grupos.** Cada grupo debe estar en los rangos de `DevWave` que deciden:
- de qué jefe salen (`DevWave_JefeDe`, `DevWave_DesdeJefe`);
- el reparto por jugador (`DevWave_RepJ`);
- qué refuerzos mueren con el jefe (`Rfz_Matar`).

**Portales.** Un índice por jefe (0, 3 y 6). Para sumar otro jefe hay que tocar:
- `Por_Jefe`, que dice de quién es el portal;
- el rango de `Por_Tic`;
- `Por_Llamar`, con el jefe b y el escenario elegido (`Por_Todos`);
- `Por_Lanzar*` y `Por_Quitar*`.

**v34l: entre waves y entre mapas.**
- Sin bonus entre waves: `Ola_PremiarYa` sólo cierra la misión (`Mis_Fin`) y sortea la Evo; `RefP_Jug`,
  `Mal_Cartas`, `Premio_Hud` y `Evo_Hud` quedan sin uso.
- Tiempos: gracia 1,5 s (`Ola_Premiar`), panel 0,01 s (`Ola_PremiarYa`), presentación 8,5 s (`Ola_SeguirMis`,
  `Mis_Previa`). Para alargar la espera, tocar la gracia.
- Evo enemiga en `EvoK_Hud` (llamada tras `Evo_Hud` en `HB_Jugador`), modelo `EvoCuadro.mdx` ('upmE') con 4
  secuencias (fila, apila, desapila, columna). El recorrido de los textos usa las mismas cifras que
  `cuadro_evo_v34l.py`: si se mueve una, mover la otra.
- `Evo_Sortear` también en `Ronda_Lanzar__0` (wave 1 de cada mapa).
- Entre mapas: `Ronda_DescansoEmpezar` → `Mapa_Pasar` → `Mapa_Salir`. La pantalla de listos ya no existe; las
  informativas «Tus mejoras» (`Info_Ir`, `Info_Piezas`, `Info_Siguiente`) siguen en el j para moverlas a otro sitio.
