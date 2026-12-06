# Plan de trabajo: Armero v3, todo 3D en Blender (Claude Code + Codex)

**Decisión de Rafael (2026-12-06):** todo el video se hace en 3D con Blender, con un estilo único. Los personajes son 2D de silueta clara con contorno de tinta, como en `identidad/radio-v3.png`, y los escenarios son 3D con materiales táctiles.
**Spec obligatoria:**
- `identidad/identidad.json` ("Tinta y ámbar"): paleta, línea, subtítulos, luz, cámara, dirección por plano y revisión.
- `identidad/armero-concepto.png`: referencia de color y atmósfera, no de geografía.

Si algo choca entre archivos, gana `identidad.json`, luego `CONTEXTO_PROYECTO.md`, luego este plan.
**Versión anterior:** el video actual (v2) mezcla 3D de Blender con ilustraciones 2D de IA. Sus hojas de imágenes están en `referencias/v2_actual/`. Se usa solo como guía de encuadre y contenido; no se reutilizan sus ilustraciones.
**Aprobación:** Rafael aprueba cada hoja de imágenes fijas antes de animar o renderizar completo, y cada unión a `main`.

## Reglas globales
- La voz (`voice/voice.mp3`) nunca se edita. Los cortes son los de `identidad.json` → `planos` (iguales a `work/shots.json`). 1080x1920, 30 fps, 95,47 s.
- **Escenas como código.** Cada plano se arma con un script de Python para Blender en `blender/planos/<id>.py`, que carga recursos de `blender/assets/`. Así los dos agentes pueden leer, revisar y unir cambios en git. Los `.blend` binarios solo se usan para recursos (personajes, radio, iglesia) y se guardan normal en git; mantenlos por debajo de 50 MB (GitHub rechazó LFS por falta de cuota).
- **Un solo look para todos los planos:**
  - el mismo material toon de 2 o 3 tonos,
  - el mismo contorno (Freestyle o Line Art) con los grosores de la guía: 7–10 px en silueta, 3–5 px en rostros y objetos cercanos, 1–2 px en arquitectura,
  - la misma paleta y la misma corrección de color final.
- **Personajes con rig:** Andrés, el papá, Sofía, el cura y los vecinos tienen un rig único. No se regeneran por plano.
- **Audio:** música a −6 dB respecto a la voz y efectos a −6 dB o menos (`work/mix.py`).
- **Subtítulos:** van en composición final con el estilo de la guía (Montserrat Black 76 px, contorno de tinta de 8 px, una palabra en ámbar, al 70 % de la altura y siempre a la misma altura).

## Tareas
| # | Tarea | Dueño | Depende de | Terminado cuando |
|---|-------|-------|------------|------------------|
| B1 | Sistema de look: material toon, contorno, paleta y corrección de color como recurso reutilizable (`blender/assets/look.py`) | Codex | – | Una hoja con la radio, un muro encalado y Andrés con el mismo look, aprobada por Rafael |
| B2 | Rigs de personajes: Andrés (chaqueta mostaza, flequillo lateral), papá (más alto, hombros anchos, bigote y lentes), Sofía (rosado, moño, zancada corta), cura y 4 vecinos. Hoja de personaje con frente, 3/4, perfil y 6 expresiones | Codex | B1 | Hoja de personajes aprobada |
| B3 | Interior de la radio: corregir la v3 (ventana de madera con reja en vez de shoji, mesa a altura normal, dial ámbar con reflejo en el vidrio, polvo solo en el haz, luz de ventana en el latón) | Codex | B1 | Imágenes fijas de `hook` y `end` aprobadas |
| B4 | Pueblo: plaza, iglesia en tres cuartos según la foto real (torre lateral con reloj, cúpula posterior, fachada blanca), casas con teja, ceniza cayendo y versión nocturna con lluvia | Codex | B1 | Imágenes fijas de `armero`, `ceniza`, `cura`, `manos`, `papa` y `rugido` aprobadas |
| B5 | Geografía: Nevado del Ruiz con cráter y glaciar, erupción, cañón con relieve, lahar con un tronco que se sigue entre cortes, crecida, y un Armero reconocible al final | Codex | B1 | Imágenes fijas de `erupcion`, `como`, `glaciar`, `lahar` y `crece` aprobadas |
| B6 | Animación de cada plano según `identidad.json` → `planos` (cámaras, actuación, carrera con manos unidas y pies en el suelo) | Codex | B2–B5 | Previsualización en baja resolución aprobada |
| B7 | Esqueleto de la línea de tiempo: script que crea las escenas y cortes desde `work/shots.json`, marcadores por frase y orquestación del render por plano | Claude Code | – | `blender/build_timeline.py` genera 19 escenas con la duración exacta |
| B8 | Objetos de datos: periódico, mapa de 48 km (`como`) y mapa de riesgo (`mapa`) como objetos 3D legibles, marcados como recreación | Claude Code | B1 | Imágenes fijas legibles a 360 px |
| B9 | Tiempos por palabra y subtítulos con el estilo de la guía | Claude Code | – | Subtítulos alineados ±2 cuadros en 5 palabras revisadas |
| B10 | Audio: efectos y música (ElevenLabs si Rafael los sube) y mezcla | Claude Code | B6 | `mix.py` imprime música −6,0 dB y efectos ≤ −6,0 dB |
| B11 | QA de cada entrega con la lista `revision` de `identidad.json`: 360 px sin audio, pies, manos, paredes, parpadeo de líneas, partículas | Claude Code | cada entrega | Reporte en `MENSAJES.md` |
| B12 | Render final por planos, montaje, subtítulos, volumen a −14 LUFS y entrega | Claude Code (render en el PC de Rafael) | B6–B11 | MP4 de 95,47 s con QA limpio |
| B13 | Verificar las cifras (29.000 habitantes, más de 20.000 muertos, 48 km, 50 km/h, 9:09 p. m., 11:30 p. m.) con fuentes | Claude Code | – | Fuentes citadas en `coordinacion/fuentes.md` |

Orden: B1 → (B2, B3, B4, B5 en paralelo) → B6. En paralelo, B7, B8, B9 y B13. Al final, B10, B11 y B12.

## Notas técnicas
- **Dónde renderizar:** en el PC de Rafael con EEVEE y GPU. El entorno de Claude Code en la nube tiene Blender 5.3 (`pip install bpy`), pero solo con Cycles en CPU, y sirve para imágenes fijas de prueba, no para los 2.864 cuadros.
- **Base de B3:** `blender/assets/radio-v3.blend` (Blender 5.3, Cycles, 1080x1920, 461 objetos, sin rig ni animación, contorno hecho con material "Tinta" y no con Freestyle). Abre y renderiza igual en la nube (`referencias/radio-v3_render_nube.png`, 11 s al 40 % de resolución).
