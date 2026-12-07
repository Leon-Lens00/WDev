# Dev Mission v29y: maná de la R y presentación de jefes

Base: v29x (b1a69545…, prueba a20afc50…). Fuentes en `work/titulo-devmission-20261026/scripts/`:
`v29y.py`, `objetos_v29y.py`, `pres_v29y.txt`, `hacer-v29y.sh` y `entrar-v29y(-prueba).sh`.

## Pedido (02/12/2026)

- Leon, primero: "me da la idea de que el mana al inicio de cada mapa sea 0 y regenere 1 por segundo o menor, matar
  a un enemigo curaría 1 de mana, elites 2 y boss a todos los jugadores una cantidad, así la R no sería tan
  spameable".
- Leon aceptó la propuesta: "Está bien esa, más la R con cd implementar, adicional dale check a los modelos de
  presentación ya que no se muestran".

## Maná de la R

- **Coste y recarga.** Sólo la R cuesta maná: 100, la barra entera. Recarga 20 s (antes 27 o 36,45 s, sin maná).
  - Puentes ANcl del controlador: ATb4, ACb4, AIq4, AFq4, AVq4, ASq4, ALq4, AYq4 y AKq4.
  - El juego bloquea la R sin maná con su aviso propio.
- **Máximo y regeneración.** Máximo 100 y 0,5/s. En el w3u de los 9 personajes: `umpm` 85 y `umpr` 0,45, más la
  inteligencia 1 (+15 de maná y +0,05/s). `umpi` 30.
- **Inicio de cada mapa.** 30 de maná. `Etapa_Montar` llama a `Man_Fijar`. El primer controlador empieza con 30.
- **Bajas** (`Man_Baja`, llamada desde `Oro_Muerte`, con la clasificación de `Mvp_Muerte`):
  - común +1 y élite +5, al que mata y a los héroes a menos de 1200 del muerto;
  - jefe +40 a todos;
  - +30 a todos al salir cada jefe (`DevJefe_Aparece`).
- **Sin maná durante la R.** Las bajas hechas por las técnicas (la fuente `Cop_FU`) no dan maná durante la R y 15 s
  más (`Man_RFin`, que abre `Man_Hechizo` al lanzarla).
  - Límite: en esa ventana tampoco dan maná las bajas de Q, W y E. Las de las armas sí.
- **Descanso.** `Ronda_Reponer` ya no llena el maná.
- **Al revivir o cambiar de personaje.** RapidPair borra el controlador. `Vidas_Retirar` y `Pj_Cambiar` guardan su
  maná y `Game_Cuerpo` se lo pone al nuevo.
- **Cartas de recarga.** No había cartas que bajen la recarga de las técnicas: las de "-% de recarga" son de armas y
  del dash. No había nada que convertir.
- **Textos.** Libro y tooltip: "Recarga 20 s, 100 de maná."
- **Registro de la prueba** (`lat/v29y-1.txt`):
  - cada R: `mana r p= tras= desde= comun= elite= jefe= aparece=`, con el maná tras pagar, los segundos desde la R
    anterior y lo ganado por fuente desde la R anterior;
  - `mana jefe aparece +30`;
  - `mana mapa p= e=`.
- **Objetivo.** Una R cada 45-70 s de pelea y al menos una por jefe. Ajustar con los registros.

## Presentación de jefes

Ver el informe `informes/errores/2026-12-02-103840-devmission-v27u-presentacion-jefes.md`.

- v29y reimporta los 83 PresRaza/PresJefe sin recortar, desde v27t (iguales a v26u).
- Coste: +3,6 MB comprimidos.

## Estado

- **Compiled / Validated:** pJASS correcto en normal y prueba; dos pasadas iguales; reextracción por hash;
  bytes-diff (j, w3u, w3a, wts y los 83 modelos); `mpq verify` con 1687 legibles.
- Mapas:
  - v29y `94976dd4705099ed3e0f30dc275d7b68738b607bd4d4d0c14b1c05f83271efff`;
  - v29y-prueba `87f61e3de55f03f1fe4b3135427b5ec9dd701c96bdc9a2392b5509c17efc4e15`.
- **Sin jugar:** maná y bloqueo de la R, el ritmo de R, el maná al revivir y la presentación visible.
