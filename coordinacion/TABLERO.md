# Tablero de tareas

## Katie · historia 01 (desde 2026-12-07)
Plan: `docs/superpowers/plans/2026-12-07-katie-historia01-fase1.md`. Diseño: `docs/superpowers/specs/2026-12-07-katie-produccion-automatica-design.md`.

| # | Tarea | Dueño | Estado | Rama | Nota |
|---|-------|-------|--------|------|------|
| K0 | Librería de Blender (caras, personajes, movimientos, escenarios) | Codex | hecha | codex/K0-lib | Unida a claude/katie-fase1 |
| K1 | Guion a planos.json | Claude Code | hecha | claude/katie-guion-v4 | planos.json regenerado desde el guion técnico V4 (73,7 s) |
| K2 | Reparto de voces y bocas | Claude Code | tomada | claude/katie-fase1 | Bocas ahora; voces con aprobación de gasto |
| K3 | Escena 1: fijas y vista previa | Codex + Claude Code | tomada | claude/katie-fase1 | K3a fijas aprobadas; K3b vista previa en curso |
| K4 | Escena 2: fijas | Codex | libre | codex/K4-fijas | Guion V4; delegación del 2026-12-09 en MENSAJES.md |
| K5–K13 | Escenas 3 a 11 | Codex + Claude Code | libre | – | Una escena por tarea, tras aprobar la anterior |
| K14 | Montaje final | Claude Code | libre | – | Al final |

## Doctor History: pipeline y siguientes episodios (desde 2026-12-07)

| # | Tarea | Dueño | Estado | Rama | Nota |
|---|-------|-------|--------|------|------|
| A1 | Render maestro de Armero (1080 × 1920, 60 fps) | Rafael y Claude Code | hecha | claude/T7-render-final | En el Mac de Rafael con GPU; ver `episodes/armero/README.md` |
| A2 | QA final, verificación histórica y licencias de Armero | Claude Code | libre | – | Espera A1 |
| DH1 | Integrar el kit (`pipeline/`, `brand/`, `episodes/`) y la orquestación | Claude Code | en revisión | claude/orquestacion |  |
| DH2 | Tiempos por palabra y generación de SRT (fase 2) | Claude Code | libre | – | Espera DH1 |
| DH3 | Mezclador por cues con FFmpeg, M&E incluido (fase 2) | Claude Code | libre | – | Espera DH1 |
| DH4 | Plantilla de Blender y render por plano con registro de assets (fase 3) | Codex | libre | – | Espera DH1 |
| DH5 | Episodio piloto corto con presupuesto aprobado | Claude Code + Codex | libre | – | Espera DH2–DH4 y el guion de Rafael |
| DH6 | Decidir marca: retrato actual o mascota original | Rafael | libre | – | Ver `brand/README.md` |

## Armero v3 (histórico, todo en Blender)

La tabla de abajo es el plan B1–B13 de v3; la v4 avanzó por las ramas T3–T7. Se conserva como registro y no se actualiza.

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
