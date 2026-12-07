# Laboratorio vacío Toy Bullet / Dev Mission v16t

Tier 6: Tipo 91, MP5, FN SCAR, AWM, SPAS-12, Bayoneta M9, M67. Ocho escalones por arma. Bayoneta conserva golpe y visual de melee; no inventar bala. Copia aislada: suelo plano, sin objetos de escena, sin título/tienda/oleadas; conservar JASS compilado y datos/imports como base de dependencias sin activar sus flujos ajenos. Usar motor y tablas de Dev Mission sin alterar límites, cadencia o colisión. Sustituir sólo el modelo del proyectil, con opción original/sin modelo para controles.

Medición: 2 s de calentamiento, 10 s de medición, 6 s de drenaje comprobado. Misma semilla por arma/escalón. Vuelo limpio e impactos con blancos fijos invulnerables. Conteo de tiros efectivos, balas, impactos, reciclador y FPS/mediana/p95 desde rastreo Vulkan. No confundir modo sin blancos con escena de 200 enemigos. pJASS + reextracción de miembros y preservación de original. Leon abre el juego desde lanzador separado. No asignar FPS antes de medir.

## Cierre del armado

W3X, lanzador, manifiesto y evidencias de compilación en `work/bench-misiles-toy-20261110/`. El alcance de CodeGraph se comprobó con `Bench_Tick build.py analizar.py analyze` (tres fuentes). El FPS y el funcionamiento en partida se medirán al ejecutar el mapa con el lanzador. El analizador ya reprodujo ocho etapas de 50 FPS y p95 de 20 ms con muestras sintéticas, e identificó el caso sin muestras y el bloqueo por drenaje.

## Revisión rápida

4 y 8 tiradores por arma, 14 etapas en `-todo` (4 min 12 s), 2 por arma (36 s). El registro declara el total desde el primer escalón. El analizador mantiene compatibilidad con sesiones de la versión anterior. La copia previa se conserva en `base/ToyBullet-Tier6-Lab-1a8.w3x`. El pool sigue desactivado, como en el W3X v16t exacto.
