# Tilly Smith

Short del mismo canal que Armero.

**Lee primero `HISTORIA.md`: es el texto vigente.** El guion cinematográfico, el storyboard, la voz y los tiempos todavía corresponden al texto anterior (`guion/v1.txt`) y se rehacen cuando Rafael apruebe la historia.

Empieza por `GUION_CINEMATOGRAFICO.md` (qué se ve) y `STORYBOARD.md` (cómo se construye).

- `guion/v1.txt`: guion con marcas de voz para ElevenLabs.
- `voz/voz_v1.mp3`: voz original, no se edita. Está a −27,7 LUFS; el volumen se sube en la mezcla.
- `guion/tomas.json` y `guion/ficha_tilly.md`: fuente del guion cinematográfico. `guion/guion_md.py` arma el `.md`; no lo edites a mano.
- `voz/voz_v1_montada.mp3`: la voz con tres pausas; es la del montaje.
- `tiempos/tiempos.py`: genera `planos.json`, `tomas.json` y `subtitulos.srt` desde `palabras.json`; con `--voz` monta la voz con pausas. Si cambia la voz, cambia `palabras.json` y se vuelve a correr.
