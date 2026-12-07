# Laboratorio de pings modificados · 27/10/2026

Autorización: crear modificación y probarla. Objetivo Classic1.27b, MDX800. Base aislada armonia-v2; no tocar mapas activos ni instalación.

Crear dos familias distinguibles (S circular y A rombo), conservando nombres y tiempos nativos, más regla dispersa que cruza los límites del minimapa. Revisar modelo/animaciones en visor3D orbital con ejes antes de juego. Crear copia W3X con comandos para PingMinimap y PingMinimapEx simple/flash/ataque, rojo254, superposición y cambio de cámara/color del jugador. Comparar Alt+clic y ataque automático. No presumir canal privado, recorte ni cobertura de pantalla.

Verificación: MDX/MDL relectura, seis secuencias, imports/texturas, MPQ/validate/pJASS y roundtrip; capturas nativas de cada familia/variante y cierre por identidad de partida propia. Guardar resultados observados y límites. Si el modelo no funciona, diagnosticar en copia sin alterar HUD base. Pendiente: crear fuentes y ejecutar.

## Resultado del tramo

Modificación y prueba realizadas en ping-lab-v2-20261027. Modelo/BLP/MPQ/roundtrip, pJASS durante play y visor3D verificados. Simple=S, Flashy/Alt+clic=A, ataque=S. Overflow demostrado, F10 encima. Sesión interrumpida después deF10; proceso ya cerrado alretomar, retorno de lanzador desconocido. Avisos automáticos/-basic/-stack/cámara y otrasresoluciones quedan sin ejecutar. Alcance real en native-results.json. Fuentes bajo índice scripts existente, sync correcto.
