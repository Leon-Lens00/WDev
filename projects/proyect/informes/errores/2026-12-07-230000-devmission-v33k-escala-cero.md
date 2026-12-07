# Dev Mission v33k-v33m: comunes y élites con modelo de jefe a escala 0

- **Fecha / origen:** 07/12/2026, chat de Integration (Claude). Mapa TerrainDev-Titulo, v33k a v33m (4 variantes cada una).
- **Síntoma (Leon):** las comunes y élites del Negro Cabeza salen a escala 0 y no se ven. Esperado: verse a la escala del jefe.
- **Causa confirmada:**
  - `scripts/objetos_v33k.py` escribió `usca` (escala) y `ussc` (escala de selección) de los 89 tipos `zb`/`zx` con tipo
    de variable 2 (unreal).
  - UnitMetaData.slk los declara `real` (tipo 1), y todas las demás unidades del w3u usan 1.
  - Con el tipo cambiado, el juego no aplica el valor y la unidad queda a escala 0.
  - Comprobado recorriendo el w3u de v33m contra UnitMetaData. Sólo esas 89 filas fallan en usca/ussc.
- **Otras diferencias de tipo encontradas, sin tocar:**
  - `udef` con tipo 2 en 10 héroes (h005, h006, hIva, hIvb, hFnx, hInv, hSld, hLob, hYtx, hShi); debería ser entero.
  - `ucbs` y `ucpt` con tipo 1 en `dcst`.
  - No hay síntoma visible de ninguna de ellas.
- **Fallo relacionado (mismo informe):** los iconos de jefe de la raza 9 en adelante (`yi90`-`yi99`, `yiA0`-`yiD9`) salían
  grandes desde ESD. `Hud_EscTipo` sólo tenía la escala 0,5 hasta `yi89`.
- **Corrección:** v33n (07/12/2026).
  - `objetos_v33n.py` corrige el tipo de toda fila cuyo usca/ussc no coincida con UnitMetaData; el script exige que sean
    las 89 `zb`/`zx`.
  - `v33n.py` añade las escalas de los iconos.
  - Hash de v33n: 66a1fa78.
- **Estado:** corregido, pendiente de verificar en partida.
- **Regla:** al escribir campos de objeto, tomar el tipo de UnitMetaData (`real` = 1, `unreal` = 2), no del valor.
