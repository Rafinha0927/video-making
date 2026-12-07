# Kit inicial Doctor History
1. Extrae en una carpeta nueva del repositorio llamada pipeline (no reemplaza AGENTS.md ni CLAUDE.md).
2. Tras revisar ROADMAP.md, agrega a ambos archivos de instrucciones existentes una referencia a pipeline/AGENT_HANDOFF.md para episodios nuevos, preservando todas sus reglas actuales.
3. Claude crea episodes/<slug>/manifest.json usando manifest.example.json y hace:
   python3 pipeline/audio.py episodes/<slug>/manifest.json
   Esto solo lista solicitudes, sin gastar créditos. Para generación real, configurar ELEVENLABS_API_KEY fuera de Git, ID de voz válido, ffprobe instalado, permisos comerciales y aprobar límite de solicitudes; luego añadir --execute --max-requests N.
4. Los archivos quedan en episodes/<slug>/audio. El kit no integra todavía el alineador, Blender ni el mezclador de Armero; ver las etapas del ROADMAP.md.
