# Tablero de tareas (Armero v3, todo en Blender)

Estados: `libre` → `tomada` → `en revisión` → `hecha`. Solo el dueño mueve su tarea. Antes de tomar una tarea, haz `git pull` y revisa que siga `libre`.

| # | Tarea | Dueño | Estado | Rama | Nota |
|---|-------|-------|--------|------|------|
| B1 | Sistema de look | Codex | libre | – |  |
| B2 | Rigs y hoja de personajes | Codex | libre | – | Espera B1 |
| B3 | Interior de la radio | Codex | libre | – | Espera B1. Base: `blender/assets/radio-v3.blend` |
| B4 | Pueblo e iglesia | Codex | libre | – | Espera B1 |
| B5 | Volcán, cañón y lahar | Codex | libre | – | Espera B1 |
| B6 | Animación de los 19 planos | Codex | libre | – | Espera B2–B5 |
| B7 | Línea de tiempo y cortes | Claude Code | en revisión | claude/B7-linea-de-tiempo |  |
| B8 | Periódico y mapas | Claude Code | libre | – | Espera B1 |
| B9 | Tiempos por palabra y subtítulos | Claude Code | libre | – |  |
| B10 | Audio y mezcla | Claude Code | libre | – | Espera B6 |
| B11 | QA de cada entrega | Claude Code | libre | – | Cada entrega |
| B12 | Render final y entrega | Claude Code | libre | – | Al final |
| B13 | Verificar cifras con fuentes | Claude Code | en revisión | claude/B13-fuentes |  |

Las tareas T1–T11 del plan anterior (motor three.js) quedan archivadas: el motor del navegador solo sirve de borrador.

## Tilly Smith (carpeta `tilly/`)

| # | Tarea | Dueño | Estado | Rama | Nota |
|---|-------|-------|--------|------|------|
| S1 | Texto v3 con marcas de voz | Claude Code | tomada | claude/project-thread-gozz08 | Plan: `docs/superpowers/plans/2026-12-30-tilly-v3-produccion.md` |
| S2 | Voz v3 y transcripción | Claude Code + ElevenLabs | libre | claude/project-thread-gozz08 | Depende de S1 |
| S3 | Tiempos y subtítulos v3 | Claude Code | libre | claude/project-thread-gozz08 | Depende de S2; luego Rafael aprueba la voz (A1) |
| S4 | Guion cinematográfico v3 | Claude Code | libre | claude/project-thread-gozz08 | Depende de A1; luego Rafael aprueba (A2) |
| S5 | Imágenes de las tomas | Claude Code + ElevenLabs | libre | claude/project-thread-gozz08 | Depende de A2; Rafael aprueba hoja (A3) y tomas (A4) |
| S6 | Hoja esculpida de Tilly y fijas 1C, 3B y 11B | Codex | libre | codex/S6-tilly-fijas | Depende de A4. Look: `tilly/LOOK.md` |
| S7 | Fijas de las demás tomas | Codex | libre | codex/S7-tilly-fijas | Depende de A5 |
| S8 | Animación | Codex | libre | codex/S8-tilly-animacion | Depende de A6 |
| S9 | Textos en pantalla | Claude Code | libre | claude/project-thread-gozz08 | Depende de A2 |
| S10 | Música, efectos, mezcla y montaje | Claude Code | libre | claude/project-thread-gozz08 | Depende de A7 |
| S11 | Render final | Rafael (PC) | libre | – | Depende de A8 |
