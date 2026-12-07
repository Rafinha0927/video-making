# Doctor History — pipeline de producción v1
## Objetivo
Un guion aprobado da lugar a un episodio vertical original, con narrativa, storyboard, voz, efectos sonoros por clip, música, animaciones, montaje, QA y versiones multilingües. Claude Code es el orquestador principal y coordina guion, audio y posproducción. Codex crea lo visual en Blender y se le llama con `codex exec`. ElevenLabs genera voz, efectos, música y, si hace falta, imágenes o clips, a través del MCP del plugin. Se respeta la división de Armero (ver `coordinacion/ORQUESTACION.md`). No se publicará ni se gastarán créditos sin autorización expresa.
## Contrato de producción
- Formato maestro 1080×1920, 60 fps de salida (previsualización 540×960 a 30 fps). Generar movimiento nativo cuando sea factible; documentar cadencia de clips externos.
- Identidad Tinta y ámbar: reutilizar identidad/identidad.json y look.py de Armero como base, no sus personajes o escenas indiscriminadamente.
- Duración por episodio según guion; referencia 45–90 s, no límite rígido. Una acción dominante por plano.
- Narración continua, no una voz generada por clip: evita discontinuidades. La narración aprobada manda sobre los cortes.
- Una pista instrumental global; ambientes y efectos (SFX) separados por escena. No inventar sonidos para cada momento si el silencio funciona mejor.
- Exportar imagen limpia, M&E (música y efectos sin voz), mezcla completa ES y EN, SRT y metadatos por idioma. Evitar texto narrativo incrustado en el maestro internacional. Rótulos diegéticos pueden requerir adaptación.
- Un único Short por historia; añadir audio alternativo en YouTube Studio cuando esté habilitado.
## Etapas y puentes
| Etapa | Responsable | Entrada | Salida / control |
|---|---|---|---|
| 01 Guion | Claude | texto, idea, fuentes | guion original con frases, lista de afirmaciones y referencias; marcar dramatizaciones |
| 02 Desglose | Claude | guion aprobado | manifest.json con escenas estables, intención, acción, cámara, personajes, audio y prompt en inglés |
| 03 Voz | Claude + ElevenLabs | manifest | narración ES continua y archivo de procedencia; aprobación de Rafael |
| 04 Tiempos | Claude | voz real y frases | timestamps por palabra mediante alineación; shots.json con cuadros contiguos, SRT |
| 05 Dirección y fijas | Codex | shots.json + identidad | recursos y scripts Blender por plano; hoja de contacto para aprobación |
| 06 Sonido | Claude + ElevenLabs | manifest | ambiente, foley, efectos por clip; partitura instrumental general; manifest de cues |
| 07 Animación | Codex | fijas aprobadas | previews por plano; clips generativos complejos solo con autorización explícita |
| 08 Montaje | Claude | clips, cues, voz | preview con audio y subtítulos; M&E y maestro limpio |
| 09 QA | Claude | preview | checklist de sincronía, factualidad, derechos, lectura móvil, glitches, picos y cadencia |
| 10 Exportación | Claude | aprobación Rafael | MP4 final, audio alternativo, SRT, metadatos localizados |
| 11 Publicación | Rafael | entregables | subir un Short y pistas alternas; leer Analytics para siguiente episodio |
## Estructura del repositorio
En la raíz del repositorio `video-making`: `pipeline/` (este kit), `brand/` (paleta, referencias, librería de assets) y `episodes/<slug>/` con guion.md, manifest.json, fuentes.md, shots.json, blender/, audio/, captions/, previews/, export/, qa.md. Cada episodio es independiente y lleva un `estado.json` con su etapa. Armero se queda en sus carpetas actuales (`blender/`, `guion/`, `voice/`, `work/`) y solo tiene un índice en `episodes/armero/`. No sobrescribir Armero.
## Estados y aprobaciones
draft → script_approved → plan_approved → voice_approved → stills_approved → preview_approved → final_approved. No avanzar de fase costosa sin aprobación correspondiente; generar audio solo con --execute y límite de solicitudes. No guardar claves en Git.
## Interfaz entre agentes
Claude prepara manifest.json y shots.json; Codex solo consume el contrato y entrega clips con IDs idénticos. No cambiar tiempos unilateralmente. registrar entregas en coordinacion/MENSAJES.md y TABLERO.md, preservar reglas de ramas vigentes; Rafael autoriza merges. Para cada plano: ID, rango [inicio, fin) en frames, versión del asset y codec. Claude valida duración antes de ensamblar. Si un plano falla, regenerar únicamente ese plano. Reusar audio por hash y cache, detenerse al primer error de proveedor (evitar cargos repetidos).
## Sonido por clip
Cada cue tiene id global, prompt, duración solicitada, tipo (ambiente, foley o impacto), loop, offset_s local al clip, gain_db (ajuste relativo al stem ya normalizado). El generador produce fuentes MP3 independientes, no un montaje sincronizado; Claude debe verificar el offset contra la voz y la acción final y crear una hoja de cues a partir de shots.json. Ambientes continuos se extienden con crossfades o loops; no repetir un impacto o diálogo. Mezclar con voz inteligible y música atenuada como referencia -6 dB RMS relativo a voz, aplicar ducking según escena; comprobar mezcla final alrededor de -14 LUFS y picos verdaderos <= -1 dBTP como objetivo de producción, no requisito de YouTube.
## Localización
Primero congelar voz original. Traducir y adaptar EN por escena al mismo tiempo disponible; no acelerar excesivamente ni modificar ES. Reutilizar M&E y picture master; QA de cada audio y SRT. Mantener fuentes y aviso de recreación. Verificar derechos comerciales de voces, música, efectos, imágenes y marca.
## Implementación en fases
MVP: generar el plan y el audio desde el manifiesto. `audio.py` valida y lista lo pendiente. La generación va por el MCP de ElevenLabs (procedimiento en `pipeline/README.md`). La llamada directa a la API (`--execute`) es opcional. No realiza alineación, render, mezcla o publicación automática aún.
Fase 2: Claude implementa alineación por palabra, generación SRT y mezclador por cues con FFmpeg; probar con un episodio corto sin modificar Armero.
Fase 3: Codex crea plantilla Blender y renderer por plano con asset registry y pruebas de cámara; Claude monta y valida.
Fase 4: runner orquestador con estados persistentes, presupuesto por episodio, QA y exportación multilingüe. Solo después se programa automatización recurrente si Rafael la pide.
## Documentación de la API (vía opcional)
- https://elevenlabs.io/docs/api-reference/text-to-speech
- https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert
- https://elevenlabs.io/docs/api-reference/music/compose
