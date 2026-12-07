# Razas de oleada y variantes (v32v)

Guía para añadir una raza de oleada, variantes de comunes y élites, o unidades importadas con voz. Scripts de
referencia en `Proyect/work/titulo-devmission-20261026/scripts/`: `objetos_v32v.py`, `v32v.py`, `brasil_v32v.py`,
`hacer-v32v.sh`. Antes: v32q/v32r (Grom, élites y jefes propios) en [importar-terreno.md](importar-terreno.md).

## Ids

- Filas por raza r y tipo k (0-9): común `zc`, élite `ze`, jefe `zj`, más `yi`/`yp`/`yk` (icono, presentación y barra
  del jefe; yp/yk apuntan a modelos borrados en v32n, se copian para que los ids existan).
- Tercer carácter: `Raza_Off(r)` = r×256 hasta 9 y (r+7)×256 desde 10, es decir '0'-'9' y luego 'A' 'B' 'C'.
  ':' ';' '<' no son seguros en rawcodes. Toda fórmula `'xx00' + Raza*256` debe pasar por `Raza_Off` (v32v cambió 18).
- Variantes: `zv` r k (común) y `zw` r k (élite). En el j aparecen 'zv00'/'zw00' como base de fórmulas: no son filas.
- Antes de fijar prefijos, comprobar en el w3u que están libres.

## Filas nuevas

- Copia de la fila de la raza 3 del mismo k (balance: vida, daño, armadura, velocidad, habilidades, tinte de élite,
  mejora del jefe); aspecto y ataque del nativo (SLK del juego, medidas del MDX extraído sólo para leer).
- El común y el jefe pierden el tinte; la élite lo conserva (fallo corregido en v32v).
- Si el nativo de una variante, élite o jefe no tiene el papel del tipo (cuerpo a cuerpo o distancia según la máscara de
  `Raza_Distancia`), se queda con el ataque de la fila base y sólo cambia el aspecto.
- Importados: modelo en `war3mapImported\`, su textura donde la pida el MDX (a menudo en la raíz). Si dos modelos piden
  el mismo nombre de textura, renombrar el campo de 260 bytes en uno (v32v: pattack Fetish → `FetishNegro.blp`).
- Iconos de barra `UI\HealthBarsHorizontal\JefeIconoRaza<L><k>.mdx` desde la plantilla JefeIcono2.mdx con el BTN del
  jefe. Si sale igual que el que ya está, no meterlo (bytes-diff lo exige distinto).

## Código (v32v.py)

- `Raza_DeEsc` asigna la raza por escenario; si depende del tramo, recalcular `Raza` donde cambie `Tramo`
  (Tramo_Mover, Title_Partida, Etapa_Montar).
- `Raza_Variantes` (máscara de tipos con variante), `Raza_ComunId(k)` y `Raza_EliteId(k)` (base o variante al azar).
  Los comunes se reparten mitad y mitad entre la tanda (grupo 750+k) y las llamadas del jefe B (850+k): así no cambia
  el sistema de oleadas y los rangos 700-799/800-899 que cuentan los contadores siguen valiendo.
- Tablas por id: Raza_Barras, UnitHitShape (seguir la cadena de copia hasta una fila con línea; el jefe 0 no tiene, se
  usa zj01), Hud_EscTipo, Vol_Altura. Comprobar el máximo de elseif por función (≤ ~90; v32v queda en 49).
- `Raza_Distancia`, `Raza_Plural4`, `Jefe_Cod`, precarga (todas las razas con variantes) y bucle de WaveAI.

## Voces al morir

- Fuente WAV → mono 22050 Hz, MP3 32 kbps, nivel medio (volumedetect) al de las voces del mapa (-13 dB, mediana de
  PeruVoz). Quitar duplicados por hash: en «Attack of the Brazilians» 8 bloques eran 4 voces.
- Sonidos creados una vez en `Peru_Registrar` y precalentados a volumen 0; una función `RegisterWaveDeathEvent` filtra
  por `Raza` e ids, sortea (v32v: 1 de 3), no repite la última y no pisa una voz que suena (reloj = duración + 0,2 s).

## Construcción y comprobación

`hacer-v32v.sh`: hashes de la base y de los archivos fuente (SHA256SUMS), dos pasadas iguales de objetos y j, pJASS de
normal y -lan, ids `z[vw]` del j presentes en el w3u, imports nuevos = los que no estaban en el imp, bytes-diff (sólo
cambian w3u, imp, j, wts y los iconos rehechos), reextracción por hash y verify. Peso de v32v: +1,0 MB.

## Raza con modelos importados y más waves por mapa (v32w, Torre AAA)

- **Raza con modelos propios** (raza 13 'D', `objetos_v32w.py`): un diccionario por clave con modelo importado, escala
  del común, icono del juego, nativo del que se toma `unitSound` y ataque (misil y alcance). Escala del común para unos
  130-150 de alto (`stand` del MDX × escala); la élite y el jefe los calcula `viste` como siempre. `Raza_KDe` acepta la
  letra nueva (r + 7 = 20 para 'D') y los bucles de WaveAI y precarga suben hasta la raza nueva.
- **Archivos de mapas ajenos** (`memes_v32w.py`, `preparar-memes-v32w.sh`):
  - los bloques sin nombre se nombran con `mpq name-recover` y un diccionario sacado de su war3map.j (rutas `.mp3`) y de
    los nombres de textura de cada MDX (TEXS: 268 bytes por textura, nombre en 260);
  - comprobar en los MPQ de la 1.27b cada textura del juego que pida el modelo. Las del Tinker (HeroTinker,
    TinkerBuilding, HeroTinkerTank) y Orccar no están: esos modelos salen sin textura y no se usan;
  - TGA a BLP (PIL abre los de 24 bits) cambiando el nombre en el mismo campo de 260 bytes;
  - texturas a 256 en comunes y 512 en jefes desde el mipmap que toca (`blp_rgba.cjs`), JPEG 85 (`blp_jpeg.py`);
  - modelos con `soldar.cjs` y `write.cjs` (0,01 rad, 0,5); unos 100 KB pasan a 40-80 KB;
  - evitar nombres de archivo con tildes (PolicíaPNP → PoliciaPNP).
- **Más waves en un escenario** (`v32w.py`): `Ola_Max()` (10 en la Torre, 3 en los demás) sustituye cada 3 fijo:
  - `Ola_W`;
  - las puertas de jefes, 2 × Ola_Max;
  - `JefePres_PreTic`;
  - los tipos por wave de `Fase_Siguiente`;
  - el fin del mapa en las misiones (`Mis_Ola >= Ola_Max()`), la Evo y la clave del HUD de misión;
  - las misiones, con `Mis_I()` (1..3, repetidas en la Torre).

  `Jefe_K` tiene su propia tabla en la Torre. `Tramo_Toca` cambia de tramo cada 2 waves (r ≥ 4·Tramo + 5). Cuidado:
  - una función usada antes de su definición rompe pJASS (`Ola_W` en el título: se dejó la expresión en línea);
  - un reemplazo global que también toque el cuerpo de la función nueva la hace recursiva (`Mis_I` usa otra forma).
- **Voces de jefes:** `Torre_H[k]` (entrada) y `Torre_H[10 + k]` (muerte), creadas en `Peru_Registrar`. La entrada
  suena en `JefePres_Empezar` y la muerte con `RegisterWaveDeathEvent`. Una voz nueva corta la anterior (`StopSound`).
- `hacer-v32w.sh`: las carpetas de dos pasadas (`$P/a`, `$P/b`) no pueden compartir nombre con otra extracción (el
  mapa de puntos se extrae en `$P/vb`). La línea `set Esc_Cam[i] = v` no puede llevar comentario: `revisar_puntos`
  no la lee. Peso de v32w: +3,7 MB.

## Fallo de v32v/v32w: cierre al terminar de cargar (v32x)

- `kind()` de `objetos_v32v.py`/`objetos_v32w.py` devolvía texto (3) para todo tipo que no fuera `int`/`real`/`unreal`:
  `umh1` (bool) quedó como texto. En los siguientes, `bool` → 0, y comprobar que ningún campo numérico de
  UnitMetaData quede guardado como texto (`scripts/v32x.py`).
- Al ampliar el bucle de razas de `Precarga_Todo`, comprobar que existan **todas** las filas que pide, también los
  destructibles `YN` de las presentaciones (sólo hay de las razas 0-8). Pedir ids inexistentes al cargar es sospechoso
  de cierre.
- `free(): corrupted unsorted chunks` en `runtime.log` sale en todo cierre del juego: no sirve como pista.
- **Causa real (v32y):** al quitar imports (v32n) quedaron 186 destructibles de piel con su textura ausente;
  `UserInterface_ApplySkin` con uno de ellos cierra el juego sin Errors/*.txt. Al quitar texturas, quitar o desactivar
  también sus destructibles de piel (o dejar la guarda `Skin_Falta` de `v32y.py`). Diagnóstico útil: `diag_v32y.py`
  (marca escrita con Preload antes de cada instrucción; la última línea es donde se rompe) y `bisectar-carga-v32.sh`.
- **Sin selección (v32z):** para pruebas con jugadores, `Inicio_Arranque` reparte personajes con `Ent_Azar`
  (`Ent_Libre` por jugador, `Hero_Locked`) y entra por `Inicio_Entrar`. Sin fijar `Hero_Choice` antes, todos entrarían
  como Tauren (el arreglo vale 0 y `Game_Enter` acepta la celda 0). Para volver a la selección, quitar ese desvío.
- **Presentación de jefes (v33a):** sin unidades `yp`; un `dumi` con índice de animación 140 (inclinación del
  dummy.mdx de Vexorian, como `charModel` de InventorySys) y el modelo del `zj` pegado a «origin» con ruta local.
  Un efecto pegado no sigue `SetUnitVertexColor` ni anima por la unidad: ocultar con `Hud_Ver` (escala) y no llamar
  `SetUnitAnimation` sobre el dumi. Al quitar imports, comprobar los modelos de las unidades de interfaz: v32n quitó
  `PresRaza*.mdx` y la presentación quedó vacía sin error.
- **Música (v33a):** un tema al azar por mapa sin repetir (`Mus_Elegir`), con los temas 1..10 que quedan.

- v33d (07/12/2026): v33c cerraba a todos al empezar la wave 1 del mapa 2. Lo nuevo en ese instante era la precarga
  de jefes por efecto de v33a (modelo importado pegado a un `dumi` a escala 0, destruido y quitada la unidad en el
  mismo instante) y la primera aparición de las variantes brasileñas (Fetish). v33d quita esa precarga. No precargar
  modelos como efecto efímero: `Precarga_Todo` ya crea una vez las unidades `zj`. Para reproducir un fallo de un mapa
  concreto, cambiar el inicial `integer Esc_Elegido = 0` por el escenario (pruebas `-mapa2`).

## Escala 0 en tipos nuevos (v33k, corregido en v33n)

- **Síntoma.** `objetos_v33k.py` escribió `usca`/`ussc` con tipo de variable 2 (unreal). Las 89 `zb`/`zx` salieron a
  escala 0 (Negro Cabeza invisible).
- **Regla.** El tipo sale de UnitMetaData.slk: `real` = 1, `unreal` = 2 y `int`/`bool` = 0. usca y ussc son `real`.
- **Comprobación.** `objetos_v33n.py` recorre el w3u contra UnitMetaData e informa toda diferencia de tipo. Pasarlo
  tras añadir filas.
- **Iconos de jefe.** Las razas nuevas necesitan su escala en `Hud_EscTipo` (`SaveReal(UI_HT, 3, 'yiNN', 0.5)`). Sin
  ella, el icono sale a escala 1. v33n cubre hasta `yiD9`.
