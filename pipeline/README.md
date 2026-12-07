# Pipeline Doctor History

Kit para producir episodios nuevos. Rutas de entrada:
- `ROADMAP.md`: etapas, contrato de producción y estados.
- `AGENT_HANDOFF.md`: qué hace cada agente cuando Rafael pide un episodio.
- `manifest.example.json`: plantilla del manifiesto de un episodio.
- `audio.py`: valida un manifiesto y lista las generaciones pendientes, con caché por hash. Sin `--execute` no se conecta a nada ni gasta.

La arquitectura de agentes está en `coordinacion/ORQUESTACION.md`. Armero no se mueve: sigue en sus carpetas actuales (ver `episodes/armero/README.md`).

## Generar audio: primero el MCP, la API es opcional

**Vía normal: el MCP del plugin `elevenlabs` en Claude Code.** Se probó el 2026-12-07: se genera, se descarga y se verifica sin clave de API.

1. `python3 pipeline/audio.py episodes/<slug>/manifest.json` lista lo que falta generar y lo que ya está en caché. No gasta nada.
2. Para cada solicitud pendiente, llama a `creative_generate_in_flow` (para voz, `creative_generate_speech`) con `estimate_only: true` y suma los créditos. Pídele a Rafael que apruebe el lote.
   - Tipo de nodo y modelo: efectos `sfx` con `eleven_text_to_sound_v2`, música `music` con `eleven_music_v2_5`, voz `tts` con la voz aprobada.
   - Usa un solo `flow_id` por episodio.
3. Genera con `generations_count: 1`. Nunca repitas una llamada para reintentar.
4. Consulta `creative_get_flow_run_status` hasta que salga `all_completed`. Descarga `media[].url` con `curl -f -o` en la ruta que indica `audio.py`, dentro de `episodes/<slug>/audio/`.
5. Comprueba la duración con `ffprobe`. Escribe al lado el `.json` de procedencia con estos campos: `hash` (el de `audio.py`, para que la caché lo reconozca), `flow_id`, `generation_id`, `credits`, `model_id` y `prompt`.

**Vía opcional: la API**, solo para lotes grandes que convenga automatizar. Usa `--execute --max-requests N` con `ELEVENLABS_API_KEY` guardada en el entorno, nunca en git. Para esto hace falta una clave restringida y la autorización de Rafael.

El kit todavía no hace la alineación por palabra, la mezcla, el render ni la publicación (ver las fases en `ROADMAP.md`).
