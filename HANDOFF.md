# Armero 1985: animated Short (handoff for Codex or any coding agent)

## What this is
A 1080x1920, 30 fps vertical animated Short (~95 s) about the 1985 Armero lahar, told through Andrés (16, fictional).
Narration: `voice/voice.mp3` (Spanish, ElevenLabs). Script: `work/script.txt`.
Style goal: flat 2D bean-head cartoon characters (canvas-drawn billboard "cards") inside a rich 3D world.
See `referencias/ref_*.png` for the target look (detailed, textured, cinematic lighting) and `referencias/s*.jpg` for the current render.

## Pipeline
1. `npm i three@0.160.0 playwright` and `npx playwright install chromium`
2. Timing: `python3 work/align.py voice/voice.mp3` writes `work/shots.json` (shot ids with start/end frames). Already generated.
3. Picture: `web/main.js` (three.js) exposes `window.renderFrame(f)`; `web/toon.js` draws the characters.
   Render: `node render.mjs frames "0-2863"` (JPEG per frame). Stills: `node render.mjs stills/x "100,500"` then `python3 sheet.py stills/x sheet.jpg`.
4. Sound: `python3 work/audio.py` (synth music + SFX stems), then `python3 work/mix.py voice/voice.mp3 work/music.wav work/sfx.wav`.
   Rule: music at -6 dB vs voice (gated RMS), SFX at or below that. Never edit the voice.
5. Encode: `ffmpeg -framerate 30 -i frames/f%04d.jpg -i work/mix.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest out/armero.mp4`

## Shots (ids in work/shots.json, switch in renderFrame)
hook, armero, ceniza, cura, manos, papa, periodico, erupcion, tormenta, como, glaciar, lahar, crece, rugido, corre, amanecer, cifras, mapa, end.

## Known problems to fix (from review)
1. corre (~71.5-73 s): camera starts inside a house wall, near-black frozen frames.
2. glaciar: title "AGUA + CENIZA + ROCA" overflows the frame width.
3. mapa: map too close; "MAPA DE RIESGO" never fully readable; red zone appears late.
4. ceniza/cura (14-17 s): empty tower close-up; priest cut off at bottom in front of a flat brown slab; stray quote marks in "¡CALMA!".
5. Near-camera rain drops render as thick white bars.
6. corre: characters barely move; needs a real run with camera tracking.
7. lahar: reads as a stick on flat grass. Needs a canyon with relief, animated growing mud river with debris, reaching a recognisable town.
8. glaciar: camera too close, melting not visible.
9. "48 KM" appears twice and never shows the distance volcano→town.
10. erupcion: ~4.5 s of a near-static flat graphic that doesn't match the 3D style.
11. papa reads as a child (shorter than Andrés).
12. amanecer: Andrés/Sofía have angry gritted-teeth faces; should be exhausted/grieving.
13. hook: radio doesn't visibly "talk" (add dial glow, waves).
14. Environment detail upgrade: church tower (base it on the real Armero church photo in referencias: white facade, square clock tower, dome), 1980s radio, Nevado del Ruiz with crater/glacier/ash column, lahar.
15. Optional: word-by-word captions; shorten to ~60 s.

## Constraints
Original characters only (no copying another channel's characters). Diegetic text must not be mirrored.

## Actualización del 2026-12-06: todo pasa a Blender
Rafael decidió hacer todo el video en 3D con Blender, con un solo estilo. El motor three.js de este repositorio (`web/`, `render.mjs`) queda solo como borrador y referencia de tiempos. Los fallos 1–15 de arriba describen la v1. Las nuevas tareas están en `coordinacion/PLAN.md` (B1–B13) y la norma visual en `identidad/identidad.json`.
