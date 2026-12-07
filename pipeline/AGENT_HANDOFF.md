# Instrucción compartida para Codex y Claude Code
Cuando Rafael pida un episodio nuevo de Doctor History:
1. Leer pipeline/ROADMAP.md y las instrucciones del repositorio. No cambiar reglas de Armero.
2. Claude Code: transformar guion en manifest.json (copiar manifest.example.json), verificar fuentes y presentar storyboard, lista de cues y previsión de llamadas. Esperar aprobación del guion y plan.
3. Claude Code: correr python3 pipeline/audio.py episodes/<slug>/manifest.json (sin --execute) para listar lo pendiente. Pedir presupuesto con estimate_only en el MCP de ElevenLabs y la autorización de Rafael para el lote. Generar por MCP con una toma por solicitud, siguiendo pipeline/README.md. La API con --execute es opcional y requiere una clave guardada en el entorno, nunca impresa ni en git. Revisar voz y medir tiempos reales; congelar shots.json.
4. Codex (Claude Code lo llama con codex exec en la copia del repo de Codex; ver coordinacion/ORQUESTACION.md): recibir shots.json y manifest; crear fijas por clip, presentar hoja; tras aprobación animar, entregar previews identificadas. Reutilizar look y assets cuando proceda. No sintetizar audio ni reescribir cortes.
5. Claude Code: sincronizar cues, crear mezcla y SRT, montar, validar y entregar a Rafael. Mantener imagen limpia y M&E para doblaje. Nunca subir ni publicar automáticamente.
6. Usar archivos coordinacion del repo para asignación; estados y responsabilidad de cada tarea. No acciones en main sin aprobación ni generar de nuevo archivos válidos.
