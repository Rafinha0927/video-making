# Tablero de tareas (Armero v3, todo en Blender)

Estados: `libre` → `tomada` → `en revisión` → `hecha`. Solo el dueño mueve su tarea. Antes de tomar una tarea, haz `git pull` y revisa que siga `libre`.

| # | Tarea | Dueño | Estado | Rama | Nota |
|---|-------|-------|--------|------|------|
| B1 | Sistema de look | Codex | libre | – |  |
| B2 | Rigs y hoja de personajes | Codex | libre | – | Espera B1 |
| B3 | Interior de la radio | Codex | libre | – | Espera B1. Base: `blender/assets/radio-v3.blend` |
| B4 | Pueblo e iglesia | Codex | en revisión | codex/T5-lahar-v4 | v4 · 12 |
| B5 | Volcán, cañón y lahar | Codex | en revisión | codex/T5-lahar-v4 | v4 · 07 y 08 |
| B6 | Animación de los 19 planos | Codex | libre | – | Espera B2–B5 |
| B7 | Línea de tiempo y cortes | Claude Code | en revisión | claude/B7-linea-de-tiempo |  |
| B8 | Periódico y mapas | Claude Code | libre | – | Espera B1 |
| B9 | Tiempos por palabra y subtítulos | Claude Code | libre | – |  |
| B10 | Audio y mezcla | Claude Code | libre | – | Espera B6 |
| B11 | QA de cada entrega | Claude Code | libre | – | Cada entrega |
| B12 | Render final y entrega | Claude Code | libre | – | Al final |
| B13 | Verificar cifras con fuentes | Claude Code | en revisión | claude/B13-fuentes |  |

Las tareas T1–T11 del plan anterior (motor three.js) quedan archivadas: el motor del navegador solo sirve de borrador.
