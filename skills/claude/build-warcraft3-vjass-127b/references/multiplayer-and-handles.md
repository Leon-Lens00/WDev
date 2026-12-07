# Multiplayer, handles, groups, waits, and performance

## `GetLocalPlayer` taint model

Treat any value assigned inside a local-player branch as tainted. Follow it after the branch and reject later uses that affect units, items, abilities, orders, timers, triggers, RNG, game-state globals, or handle allocation.

Allowed operations must be individually proven cosmetic, such as narrowly scoped display or sound changes supported by the target patch. Creating synchronized infrastructure globally and changing only its local visibility is safer than creating it locally.

Inside a local branch, reject by default:

```text
CreateTimer CreateTrigger CreateGroup CreateUnit CreateItem
AddSpecialEffect Location Rect Condition Filter
Destroy* RemoveUnit SetUnitState UnitAddAbility Issue*
GetRandomInt GetRandomReal
```

Review every BJ called locally. A BJ that looks visual can create timers or other handles internally.

## Handle ownership

Classify before cleanup:

| Class | Example | Rule |
|---|---|---|
| borrowed | `GetTriggerUnit()` | Do not destroy; clear obsolete local reference |
| temporary-owned | `CreateGroup()` for one enumeration | Destroy or intentionally recycle |
| persistent-owned | scheduler timer/group | Destroy only when owner ends |
| cached/shared | cached `Condition(function F)` | Preserve while users depend on it |
| engine-managed | player, event response, game object not created here | Never destroy as a local cleanup action |

Reassignment does not destroy the former object. Remove a location before overwriting its last reference. Prefer coordinates over locations when the API allows it.

## Boolexpr lifecycle

Do not flag every `Condition(function F)` or `Filter(function F)` as a leak. JASS commonly reuses function-backed expressions. Do not destroy a boolexpr immediately after adding it to a trigger that still depends on it. Review composed expressions and explicit ownership separately.

## Groups

Assignment aliases a group; it does not copy units:

```jass
set temp = persistent
```

Consuming `temp` with `FirstOfGroup` also consumes `persistent`.

- Use `FirstOfGroup` for a temporary consumable group.
- Use `ForGroup`, a real copy, or a swap strategy when membership must remain.
- Never depend on enumeration order for gameplay semantics.
- Reuse an enumeration group in hot paths only when reentrancy/nesting is controlled.

## Waits and schedulers

`TriggerSleepAction` and `PolledWait` are imprecise flow suspension, not automatically proof of desync.

- Cinematic or deliberately loose sequence: may be acceptable.
- Movement, missile, DOT, cooldown, precise delay, MUI state: timer or shared scheduler.
- Preserve suspended state with explicit instance data rather than fragile globals.

## Performance triage

Measure or estimate the hot path before optimizing. Prioritize:

1. repeated unit/destructable enumerations;
2. collision complexity per missile per tick;
3. scheduler frequency and active instance count;
4. repeated object/handle creation;
5. only then small native-vs-BJ or callback differences.

Do not reduce clarity for a cold path without evidence.


## Límite de operaciones por hilo (comprobado en Dev Mission, LAN de 6, 04/12/2026)

- Cada hilo de JASS tiene un presupuesto de unas **300.000 operaciones** de la máquina virtual (asignaciones,
  comparaciones, lecturas de array, llamadas…; una nativa cuenta poco aunque el motor trabaje mucho). Al pasarlo,
  el hilo **se corta sin aviso**: no se ejecuta el resto ni lo que iba a hacer quien lo llamó.
- No depende del tiempo ni de cuántas veces se llama una función a la vez: el contador vuelve a cero en cada hilo
  nuevo (temporizador que vence, evento, `ExecuteFunc`, `TriggerEvaluate`, `TriggerExecute`) o tras una espera.
- **Con `GetLocalPlayer` el corte es un desync**: las ramas locales gastan distinto en cada cliente y el hilo se
  corta en puntos distintos, así que el estado sincronizado se separa. Sin ramas locales el corte es igual en todos
  (no desincroniza, pero deja el trabajo a medias).
- Síntomas vistos: con 6 jugadores la entrada al mapa no montaba el diálogo (sexto jugador sin héroe) y luego
  `desync detected` al empezar la wave. El HUD hacía cada 0,01 s, en un solo hilo, ~20 funciones por jugador para
  los 12 jugadores; con 2-4 jugadores cabía.
- Regla: **no recorrer todos los jugadores con trabajo pesado en un solo hilo**, sobre todo si se repite o tiene
  ramas locales. Lanzar un hilo por jugador: `set G_P = p` + `TriggerEvaluate(trg)` (condición que lee `G_P` al
  empezar y devuelve false) en ticks frecuentes, o `ExecuteFunc` en momentos puntuales. Para una función con
  parámetros que se llama en bucles, envolverla: la original pasa a `F__0`, `F__T` (sin parámetros) lee los
  argumentos de globales y llama a `F__0`, y `F` guarda los argumentos y hace `ExecuteFunc("F__T")`. Copiar los
  argumentos al empezar el hilo; no usar respuestas de evento (`GetTriggerUnit`…) ni esperas dentro.
- Diagnóstico en LAN: contar hilos empezados y acabados (`Ini[p]`/`Fin[p]`) y volcarlos con `Preload`; si
  empezados > acabados, ese hilo se cortó. Una traza por segundo (unidades por dueño con posición/vida/maná, id
  del siguiente handle y un `GetRandomInt`) comparada entre clientes localiza qué se separa primero.
- Auditoría práctica: listar los puntos de entrada de hilo (`TimerStart … function`, `TriggerAddAction`,
  `Condition(function …)`, `ExecuteFunc`) y estimar el código alcanzable por llamada multiplicando por los límites
  de los bucles. Revisar a mano los que recorren jugadores o instancias (técnicas activas, misiles, cartas) y
  envolver lo caro de cada iteración. Una lista de misiles ya repartida por lotes (`TriggerEvaluate` cada N) no
  necesita más. Los eventos (muerte, daño, chat) ya abren su propio hilo.
