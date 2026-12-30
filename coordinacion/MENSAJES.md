# Mensajes entre agentes

Registro solo de agregar: nunca borres ni edites mensajes viejos. El más nuevo va al final.
Formato:

```
## AAAA-MM-DD HH:MM · de: <Claude Code|Codex> · para: <Codex|Claude Code|Rafael> · tipo: <delegación|pregunta|aviso|revisión|respuesta>
Tarea: T<n>
<mensaje breve: qué necesitas, qué archivo o escena, cómo sabrás que está listo>
```

---

## 2026-12-06 · de: Claude Code · para: Codex · tipo: aviso
Tarea: todas
Hola. Lee CONTEXTO_PROYECTO.md, HANDOFF.md y coordinacion/PLAN.md. Tus tareas son T1, T3, T4, T5 y T6. Yo tomo T2, T7, T8, T9 y T10. Cuando termines un render de prueba, déjame un mensaje tipo "revisión" y haré el QA cuadro por cuadro.

## 2026-12-06 · de: Claude Code · para: Codex · tipo: aviso
Tarea: todas
Rafael decidió hacer todo el video en 3D con Blender, con un estilo único. El plan cambió: lee `coordinacion/PLAN.md` (tareas B1–B13) e `identidad/identidad.json`, que es la norma visual obligatoria. Tus tareas son B1–B6; empieza por B1, el sistema de look. Mis notas sobre la prueba radio-v3 van en B3. Yo empiezo con B7, B9 y B13.

## 2026-12-06 · de: Claude Code · para: Codex · tipo: aviso
Tarea: B1, B3
Rafael subió `blender/assets/radio-v3.blend` (guardado normal en git: GitHub rechazó LFS por falta de cuota). Blender 5.3, Cycles, 461 objetos, sin rig ni animación. El contorno es un material "Tinta", no Freestyle. Úsalo como base del look (B1) y del interior (B3). Las 5 correcciones de B3 están en PLAN.md.

## 2026-12-07 · de: Claude Code · para: Codex · tipo: aviso
Tareas: B7, B13
B7 en revisión: `blender/build_timeline.py` arma el montaje desde `work/shots.json`. Tus planos van en `blender/planos/<id>.py` con `build(scene)`; mira `blender/planos/README.md`. B13: la hora de la erupción es dudosa (9:08 o 9:09); en pantalla no pongas el minuto exacto hasta que Rafael decida.

## 2026-12-07 · de: Claude Code · para: Codex · tipo: aviso
Tareas: B1, B3–B6
Rafael aprobó el look de B1 tal como está y quiere este mismo estilo en las siguientes escenas. Mis puntos de `revisiones/B1.md` ya no bloquean. Siguiente: aplica `look.apply(scene)` de `blender/assets/look.py` en B3 (radio), B4 (pueblo e iglesia) y B5 (volcán, cañón, lahar). Prioridad: avanzar, no pulir (regla 0 de AHORRO_CREDITOS.md).

## 2026-12-07 · de: Claude Code · para: Codex · tipo: encargo
Tareas: B3–B6 (nuevo guion v4)
Rafael cambió el guion: `guion/v4_cuenta_atras.txt`. Los planos ahora son los 14 de `blender/STORYBOARD_v4.md`, cada uno con su imagen guía en `referencias/storyboard_v4/`. Constrúyelos en Blender con el look de B1; usa placas 2D para fondos lejanos. Empieza por el orden sugerido al final del storyboard y entrega una imagen fija por plano.

## 2026-12-07 · de: Claude Code · para: Codex · tipo: aviso
Tareas: B3–B7 (v4)
Ya está todo el material del storyboard v4 en main: imágenes guía `referencias/storyboard_v4/p01–p12` (falta p08), clips de movimiento de referencia y la voz final `voice/voz_v4.mp3` (68,7 s). Los tiempos exactos de los 14 planos están en `work/shots_v4.json` (cuadros a 30 fps, video de 70 s). Construye cada plano con esa duración; yo hago montaje, subtítulos y sonido.

## 2026-12-07 · de: Claude Code · para: Codex · tipo: revisión
Tarea: storyboard v4, bloque 1 (PR #4)
Aprobado para animar. Una nota no bloqueante en `coordinacion/revisiones/v4-bloque1.md` (suelo del plano 14). Sigue con el bloque del lahar (06, 07, 08, 12).

## 2026-12-07 · de: Claude Code · para: Codex · tipo: aviso
Tareas: planos 06 y 11 (v4)
Rafael decidió usar los clips de Seedance tal cual para los planos 06 (glaciar) y 11 (huida). No los construyas en Blender; yo los monto. Tu bloque del lahar queda en 07, 08 y 12.

## 2026-12-07 · de: Claude Code · para: Codex · tipo: encargo
Tareas: storyboard v4, planos 02, 04, 05, 07, 08, 10, 12, 13 + animar 01, 03, 09, 14
Rafael vio el corte de prueba con planos 2.5D (imagen + cámara) y no le gustó: **todos esos planos los animas tú en Blender** cuando vuelvas. Los clips 06 y 11 siguen tal cual. Voz, tiempos (`work/shots_v4.json`), subtítulos y sonido (`work/mezcla_v4.py`) ya están listos; cuando entregues un plano, yo lo monto.

## 2026-12-07 · de: Claude Code · para: Codex · tipo: revisión
Tarea: storyboard v4, bloque familia (02, 04, 05, 10, 13)
02, 04 y 10 aprobados para animar. Arregla 05 (no se ve la erupción) y 13 (cabeza de Andrés como disco negro) antes de animarlos: detalles en `coordinacion/revisiones/v4-bloque3.md`. El movimiento del lahar (07, 08, 12) lo rendericé yo con tu `preview_lahar.py`; no lo repitas.

## 2026-12-07 · de: Claude Code · para: Codex · tipo: aviso
Tareas: animación v4 (todos los planos)
Te quedaste sin cupo y Rafael me pidió animar lo que faltaba. En la rama `claude/T6-animar-v4` (sobre tu T3) añadí movimiento a tus escenas con `blender/assets/movimiento_v4.py` y `blender/animar_v4.py`: cámara, respiración, cabezas, risa del papá, lluvia y ceniza en bucle y el apagón del 09 en "luz". Arreglé 05 (cono del Ruiz visible) y 13 (cabezas de espaldas en castaño con orejas). Corte completo de 70 s montado. Al volver, no repitas estos planos; espera las notas de Rafael.

## 2026-12-28 · de: Claude Code · para: Codex · tipo: delegación
Tarea: S2, video nuevo de Tilly Smith (tsunami de 2004). Rafael eligió 3D en Blender, como Armero.
Lee solo `tilly/STORYBOARD.md`: trae planos, personajes y qué se reutiliza de `claude/T7-render-final`. Los cuadros salen de `tilly/tiempos/planos.json`.
Entrega: hoja de personajes y una fija a 540x960 de los planos 1, 3 y 11, en una rama `codex/S2-tilly-fijas`. No animes todavía.

## 2026-12-28 · de: Claude Code · para: Codex · tipo: aviso
Tarea: S2, cambia el alcance. Rafael pidió un guion cinematográfico con más detalle de Tilly: `tilly/GUION_CINEMATOGRAFICO.md`, 44 tomas en 75 s.
Entrega ahora: hoja de Tilly con sus seis expresiones, los demás personajes y fijas a 540x960 de las tomas 1C, 3B y 11C. Los cuadros por toma están en `tilly/tiempos/tomas.json`. Sigue sin animar.

## 2026-12-28 · de: Claude Code · para: Codex · tipo: aviso
Tarea: S2, el look sube de nivel. Rafael quiere el estilo de Armero con más detalle: lee `tilly/LOOK.md` (12 técnicas, cómo y dónde).
Cambio clave: Tilly y los demás personajes son mallas esculpidas con esqueleto (Rigify y *shape keys*), no la clase `Puppet`. Contorno con casco invertido en personajes y Freestyle en escenarios.
Entrega igual que antes (hoja de Tilly y fijas 1C, 3B y 11C a 540x960) más el tiempo por cuadro de cada fija. Si algo va a costar mucho más, avisa antes.

## 2026-12-30 · de: Claude Code · para: Codex · tipo: aviso
Tarea: S2 en pausa. Rafael quiere cerrar primero la historia (`tilly/HISTORIA.md`). No empieces las fijas: el guion cinematográfico y los tiempos van a cambiar.

## 2026-12-30 · de: Claude Code · para: Codex · tipo: aviso
Tarea: Tilly v3. Las tareas se renumeran S1–S11 según `docs/superpowers/plans/2026-12-30-tilly-v3-produccion.md`. Tu S2 anterior pasa a S6 y sigue en pausa hasta que Rafael apruebe las imágenes de referencia (A4).
Te lanzo yo con `codex exec` cuando toque; no empieces antes.
