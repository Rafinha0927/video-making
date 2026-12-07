# Instrucción compartida para Codex y Claude Code
Cuando Rafael pida un episodio nuevo de Doctor History:
1. Leer pipeline/ROADMAP.md y las instrucciones del repositorio. No cambiar reglas de Armero.
2. Claude Code: transformar guion en manifest.json (copiar manifest.example.json), verificar fuentes y presentar storyboard, lista de cues y previsión de llamadas. Esperar aprobación del guion y plan.
3. Claude Code: usar python3 pipeline/audio.py episodes/<slug>/manifest.json primero sin --execute. Pedir clave ElevenLabs configurada como variable de entorno y voz aprobada; nunca imprimirlas. Solicitar autorización de gasto por lote y ejecutar con --execute --max-requests N. Revisar voz y medir tiempos reales; congelar shots.json.
4. Codex: recibir shots.json y manifest; crear fijas por clip, presentar hoja; tras aprobación animar, entregar previews identificadas. Reutilizar look y assets cuando proceda. No sintetizar audio ni reescribir cortes.
5. Claude Code: sincronizar cues, crear mezcla y SRT, montar, validar y entregar a Rafael. Mantener imagen limpia y M&E para doblaje. Nunca subir ni publicar automáticamente.
6. Usar archivos coordinacion del repo para asignación; estados y responsabilidad de cada tarea. No acciones en main sin aprobación ni generar de nuevo archivos válidos.
