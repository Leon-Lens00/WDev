# Incorporar Proyect y UI Studio a WDev ·23/10/2026

Autorización: el usuario pidió añadir las dos carpetas identificadas en la
auditoría de GitHub. Destino privado Leon-Lens00/WDev, main; base8c38cc1.

Fuentes originales (no se mueven):
- `/home/snz/Documentos/ChatGPT/Proyect/` → `projects/proyect/`.
- `/home/snz/Documentos/WarDatsPy/ui-studio/` → `tools/ui-studio/`.

1. Inventariar y copiar fuentes, pruebas, documentación, recursos de entrada,
   modelos/exportaciones y resultados ligeros. Conservar dist de UI Studio porque
   contiene su JavaScript activo. No ejecutar compiladores ni mapas.
2. Excluir metadatos Git/CodeGraph, dependencias instaladas, runtimes/Wine, ROMs,
   upstream descargado, builds/artifacts regenerables y evidencia multimedia
   masiva. Conservar muestras finales seleccionadas; documentar exclusiones y
   referencias externas. No tratar el repositorio como respaldo literal del disco.
3. Guardar inventario con SHA256 de cada archivo incorporado y lista de exclusiones;
   comprobar igualdad con las fuentes, ausencia de secretos evidentes y de blobs
   de100MiB. No cambiar contenido funcional para esta incorporación.
4. Revisar staging, hacer commit y push sin forzar. Si main avanza, integrar
   conservando cambios ajenos. Comprobar el commit y árbol en GitHub al terminar.

Dependencias: autenticación gh existente y checkout WDev limpio/sin divergencia,
confirmados al empezar. Publicación ya autorizada; no se necesita otra aprobación.
Las rutas absolutas en instrucciones y scripts son contexto de esta PC; documentar
que otra instalación necesita configurar dependencias/rutas y recrear índices.

Estado final: incorporación publicada y verificada en main mediante commit
`0f910e669d7590784d6b17753b902c607fe22d74`. Se comprobaron17711archivos copiados
con SHA256 y con los blobs preparados en Git, sin diferencias ni hallazgos del
escaneo de credenciales evidentes. El árbol remoto y local coinciden exactamente
(`b4db8092c112e086ae356462c4db6c998a1198ac`), repositorio aún privado y checkout
WDev limpio. Las dos raíces se consultaron también por API GitHub.

Destino: projects/proyect y tools/ui-studio. Inventario/exclusiones/guía en
docs/proyectos-locales*.json y docs/proyectos-locales.md del repositorio. Son
copias seleccionadas; no hay sincronización automática. Los originales no se
movieron ni se cambiaron sus fuentes funcionales. Este cierre del plan se guarda
localmente después de la publicación de la copia preparada anteriormente.

Tres vídeos finales superan la recomendación50MiB de GitHub y generaron avisos,
pero el servidor los aceptó; ninguno supera100MiB. Runtimes, dependencias,
cachés, builds y evidencia masiva permanecen fuera según la lista publicada.
Evidencia operativa: `work/github-incorporacion-20261023/verification.json`,
push.log y published.json. Sin compilación ni pruebas de juego para esta copia.
