# Preload en Classic 1.27b: precarga y registros

Observado en Dev Mission (TerrainDev-Titulo v14g..v16p, 02-08/11/2026) en esta PC con Proton/DXVK. Son ensayos de un
mapa y una máquina, no una certificación del motor. `Preload*` tiene dos usos distintos que no deben mezclarse.

## 1. Precarga de recursos (quitar tirones)

- `Preload(ruta)` + `PreloadEnd(seg)` sólo leen el archivo a la caché del sistema. El modelo, la unidad o la habilidad
  se cargan de verdad en su **primer uso**: ese primer uso es el que provoca el tirón en partida.
- **No usar `Preload` para precargar.** Desde Dev Mission v32n (06/12/2026) `Precarga_Todo` no lleva ningún
  `Preload` ni `PreloadEnd`. Una revisión encontró 103 modelos de técnicas de héroes que sólo tenían `Preload`, es
  decir, sin precarga real; pasaron a efecto. Sólo es una revisión del script; la ausencia de tirones no está medida.
  Regla: todo recurso se precarga **usándolo una vez** lejos del área jugable; si no se puede usar, no se precarga.
- Precarga útil (`Precarga_Todo`, lanzada con `ExecuteFunc` en `main`, lejos del área jugable):
  - un `DestroyEffect(AddSpecialEffect(ruta, x, y))` por cada `.mdx`/`.mdl` del mapa o del juego que salga en partida
    (efectos, misiles, piezas de técnicas), aunque sólo se cree desde una habilidad o un misil;
  - texturas: se cargan con el modelo que las usa; no hay que precargarlas aparte;
  - `RemoveUnit(CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), tipo, x, y, 0.))` por cada tipo de unidad que aparecerá
    de golpe (oleadas, élites, jefes);
  - `UnitAddAbility` + `UnitRemoveAbility` en una unidad temporal para cada habilidad añadida en partida;
  - sonidos: nada en la carga; el calentado va aparte, ya en partida (sección siguiente).
- Revisión rápida de una precarga: toda ruta de modelo que aparezca en `Precarga_Todo` debe tener su
  `AddSpecialEffect`. Una ruta que sólo sale en `Preload` no está precargada. Al quitar un archivo del mapa, quitar
  también su línea de precarga.
- Resultado medido (A/B, mismo trabajo): v14p 3 cuadros > 50 ms y máximo 174 ms; v14q 0 cuadros y máximo 34 ms.
  La pantalla de carga dura unos 2 s más.
- Cada recurso nuevo del mapa se añade a la precarga; si no, vuelve el tirón en su primer uso.

### Calentar sonidos: distinto de precargar modelos o efectos

Un modelo, unidad o habilidad se calienta **en la carga** (`Precarga_Todo`, arriba) y basta. Un sonido no: el
`Preload` del `.wav` y un `StartSound` durante la carga no sirven. El sonido creado al usarlo (`CreateSound` +
`StartSound` + `KillSoundWhenDone`) **no suena la primera vez** y desde la segunda sí, sin ningún error.

Procedimiento comprobado (Dev Mission v18v-v18w, 15/11/2026):

1. **Ya en partida, no en la carga.** Desde la carga, lanzar temporizadores (corren al empezar la partida) que hagan
   el calentado a 1 s y repetirlo a 3 s:
   `call TimerStart(CreateTimer(), 1., false, function Son_CalentarOtra)`.
2. **Mismos parámetros que en su uso**: misma ruta, `SetSoundDuration` y `SetSoundChannel` que la función que lo
   reproduce; `SetSoundVolume(s, 0)`, `StartSound(s)`, `KillSoundWhenDone(s)`.
3. **Dos a la vez** si en el juego se solapan instancias del mismo `.wav` (estrellas cada 0,4 s, tic, golpes).
4. **Por ruta, nunca por etiqueta.** Un sonido nativo creado con `CreateSoundFromLabel` (UISounds: QuestCompleted,
   ChatroomTimerTick) **se oye aunque se ponga a volumen 0** antes de `StartSound`; Leon los oyó al empezar en v18v.
   Calentar su archivo: `CreateSound("Sound\\Interface\\QuestCompleted.wav", …)` a volumen 0 (v18w; silencio
   pendiente de confirmar en el juego).
5. Los sonidos globales creados una vez (`Son_CajaSnd`…) se calientan con su primer `StartSound` a volumen 0, también
   ya en partida.
6. Cada `.wav` nuevo que se cree por uso se añade a la lista del calentado.

```jass
function Son_CeroP takes string f, integer dur returns nothing
    local sound s = CreateSound(f, false, false, false, 10, 10, "DefaultEAXON")
    call SetSoundDuration(s, dur)
    call SetSoundChannel(s, 0)
    call SetSoundVolume(s, 0)
    call StartSound(s)
    call KillSoundWhenDone(s)
    set s = null
endfunction
```

Evidencia (grabaciones de Leon, correlación del audio con cada `.wav`):
- v18n: con sólo `Preload`, en la ronda 1 no se oyeron PuntTic ni PuntSubeFin (0,26/0,25); en la ronda 2 sí (0,96/0,94).
- v18u: con el calentado en la carga (`Son_Cero` dentro de `Precarga_Todo`), el primer cuadro perdió PuntSubeFin
  (≤ 0,10) y la 2.ª/3.ª estrella (0,19-0,36); el segundo cuadro sonó entero.
- v18v: con el calentado a 1 y 3 s de partida, el primer cuadro sonó entero (0,42-0,78).

**Antes de culpar al calentado, medir el nivel.** En v18r, PuntSube y PuntSubeFin no se oían en ninguna ronda: media
de -23/-25 dB a volumen 38/51, frente a -10 dB y 102 de las estrellas. Arreglo en v18s: subir el `.wav` con limitador
y el volumen. Si falla sólo la primera vez, es el calentado; si falla siempre, es el nivel.

### Qué NO precargar

- **Nunca `Preload` de `TitleDummy*.mdl` ni de texturas de piezas de interfaz** que toman su piel de un destructible
  (grabtree / `UserInterface_ApplySkin`). En v14q-v14u dejó invisibles los marcos de la tienda sin ningún error: la
  pieza se crea y la orden de piel tiene éxito igual. Excluir `.blp`/`.tga` y esos `.mdl` de la lista.
  Informe: `Proyect/informes/errores/2026-11-06-171024-tienda-marcos-preload-texturas.md`.
- No dar por buena la precarga porque el mapa carga: comprobar visualmente las piezas de interfaz tras añadirla.

## 2. Registros de prueba con Preload

Patrón (sólo en la variante `-prueba`; el mapa entregado no lleva registros):

```jass
// Acumular en memoria durante la prueba, con tope.
function Nota takes string s returns nothing
    local integer i = 0
    if Prueba_N < 2500 then
        set Prueba_L[Prueba_N] = s
        set Prueba_N = Prueba_N + 1
    endif
    if SubString(s, 0, 4) == "fin " then   // escribir una sola vez, al final
        call PreloadGenClear()
        loop
            exitwhen i >= Prueba_N
            call Preload(Prueba_L[i])
            set i = i + 1
        endloop
        call PreloadGenEnd("lat\\v16p-1.txt")
    endif
endfunction
```

- El archivo cae en `WarcraftIII/CustomMapData/<ruta>` (aquí
  `.../pfx/drive_c/WarcraftIII/CustomMapData/lat/`), no en `WarcraftIII/<ruta>`. Los lanzadores deben borrar (con
  `gio trash`) el registro viejo de **ese** sitio antes de la prueba para no leer uno rancio.
- Cada `Preload(s)` sale como una línea `call Preload( "s" )`: leer con `grep -ao '"[^"]*"'`.
- `PreloadGenClear()` antes de volcar; si no, se arrastran líneas de volcados anteriores.
- **Escribir el registro cuesta**: `PreloadGenEnd` puede congelar un cuadro ~170 ms. En pruebas de rendimiento, volcar
  lejos (≥ 1 s) del evento medido o al final; si un cuadro largo empieza en la escritura, no culpar al mapa (corrigió
  la conclusión errónea de v14r).
- La fecha de modificación del archivo sirve para medir cuándo llegó un evento (p. ej. latencia de trackables).
- Un nombre de archivo por versión y variante (`lat\\vNN-1.txt`), cambiado con `sed` al construir la prueba, para no
  mezclar registros entre versiones.
- El registro prueba lo que anota (fases, tiempos, recuentos); lo visual se confirma con captura o vídeo.
- Con `GetLocalPlayer` en LAN: un archivo por jugador (`lat\\j<id>-*.txt`); escribir sólo lo local no altera el
  estado sincronizado, pero no consumir RNG ni crear handles dentro del bloque local.

## Relacionado

- [multiplayer-and-handles.md](multiplayer-and-handles.md) para lo local frente a lo sincronizado.
- [testing-matrices.md](testing-matrices.md) para qué nivel de estado acredita cada prueba.
