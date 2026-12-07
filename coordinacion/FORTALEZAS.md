# Quién hace qué mejor (enrutamiento de tareas)

Decisión de Rafael: todo el video se hace en 3D con Blender. Codex, con Astra, anima mejor y se queda con lo visual en Blender. Claude Code se queda con la estructura, los datos, el audio, los subtítulos, el QA y el render.

| Tipo de trabajo | Dueño por defecto |
|-----------------|-------------------|
| Modelado de personajes, rigs, expresiones y actuación | **Codex** |
| Modelado de escenarios (radio, pueblo, iglesia, volcán, cañón, lahar), materiales, luces y simulaciones | **Codex** |
| Cámaras y animación de cada plano | **Codex** |
| Sistema de look (toon, contorno, paleta) | **Codex**, y Claude Code lo revisa contra `identidad.json` |
| Línea de tiempo, cortes, sincronización con la voz y scripts de render | **Claude Code** |
| Objetos con texto o datos (periódico, mapas) y verificación de cifras | **Claude Code** |
| Subtítulos, audio y mezcla | **Claude Code** |
| QA cuadro por cuadro, montaje final y entrega | **Claude Code** |
| Narración, música, efectos de sonido e imágenes o video generados | **Claude Code** con el MCP de ElevenLabs |
| Reparto de tareas (orquestación) | **Claude Code**, que llama a Codex con `codex exec` (ver `ORQUESTACION.md`) |

**Delegar:** si te llega una tarea del otro, o te atascas tras dos intentos, delégala con la skill `delegar-tarea`.
