# Dev Mission v24m: lo que vio Leon en v24l

Base: v24l (`TerrainDev-Titulo-v24l.w3x`, sha `7277d11a…`; intro original `7b9cafca…`). Classic 1.27b, JASS.
Fuente: mensajes de Leon del 25/11/2026 tras jugar v24l. Estado: **Validated** (construido; sin jugar).

## Pedidos y causa

1. **Nivel 2 de una mejora justo después de tomar el 1.** Las dos manos de mejoras del héroe se reparten a la vez al
   empezar el descanso (`Her_Sortear` → `Her_Cartas` ×2). El filtro de "sólo el nivel más bajo" (`Car_Heroe`, v24g)
   actúa al repartir; al elegir en la primera mano, la segunda ya tenía la misma carta, que entonces se enseña con su
   nivel siguiente. `Her_AlDia` (al abrir un paso) sólo cambiaba cartas al máximo.
   - Arreglo: al abrir un paso, una carta de la baraja del héroe (`Her_DePool`) con más nivel que la más baja que aún
     se puede tomar (`Her_MinNivel`) se cambia por otra del nivel más bajo, sin repetir ninguna de la mano.
   - Otras barajas: Armas se reparte de nuevo tras cada elección (`ArmC_Hacer` → `ArmC_Cartas`) con el mismo filtro;
     las mutaciones suben de nivel al terminar la votación (`Cua_Recuento`) y las manos se reparten al empezar el
     descanso siguiente. Ninguna tiene el fallo.
   - Sin cambiar: las cartas del dash (24, 25) no llevan cuenta de nivel (`Car_Max` 0) y valen como nivel 0 mientras
     estén disponibles, como en v24g-v24l.
2. **Vitalidad.** Daba +150/220/320/450/600 por calidad con 90 de vida base. Ahora +25/35/50/70/90.
3. **Pull al ganar.** Cada descanso viene de una oleada ganada: +1 elección de Armas y un pull extra de mejoras del
   héroe llamado "Victoria" (entra después de los guardados, dentro del tope de 5 extra).
4. **Resultado de Mutación Evo.** v24l ocultaba la mutación al azar en el resultado (sólo el nombre aparecía). Vuelve
   con icono y descripción, marcada "Sorpresa ·". El aviso al empezar la oleada sigue.
5. **Sonidos del diálogo** del vídeo nuevo (`recording_2026-11-25_15.30.52.mp4`, sha `a5869080…`, sin fondo):
   apertura 0,645-1,25 s (605 ms); el tecleo se repite exacto cada 400 ms (correlación 0,999), bucle de un ciclo
   desde 4,66 s. `scripts/sonidos_dialogo_v24m.py`, guardados en `sonidos/dialogo-v24m` con SHA256SUMS.

## Construido (v24m)

Fuentes: `scripts/v24m.py`, `sonidos_dialogo_v24m.py`, `hacer-v24m.sh`; lanzadores `entrar-v24m.sh` y
`entrar-v24m-intro-original.sh`.

| Mapa | SHA-256 |
|---|---|
| `TerrainDev-Titulo-v24m.w3x` | `56af2496c573460eed0b25772ed2a47f9e4d8a64cc586e1b743e963873a02e1d` |
| `TerrainDev-Titulo-v24m-intro-original.w3x` | `8fd01938aa18bc7cb27ae09e5d05437559c4c85a6a20ab15f5e1a489ec0fe8c5` |

Comprobado: pJASS en los dos; j igual en dos pasadas; sonidos iguales en dos pasadas; reextracción por hash del j y
los 2 WAV; bytes-diff: sólo cambian j y los 2 WAV (más attributes/listfile), ningún archivo entra ni sale; `mpq
verify`; cabecera de 512 bytes igual a la base. Copiados a WOE `Maps/Test` y comparados.

No comprobado (nada jugado): que la segunda mano ya no enseñe el nivel 2 de lo recién tomado, el pull "Victoria" y
la elección de Armas extra en pantalla, que las dos descripciones de mutación quepan en el cuadro del resultado, el
volumen y el bucle del tecleo nuevo.
