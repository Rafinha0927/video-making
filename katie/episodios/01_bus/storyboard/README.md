# Storyboard V4 — "Katie en el bus"

Storyboard de imágenes fijas generado en ElevenLabs (GPT Image 2.5, calidad media, 9:16, 1K) el 14 dic 2026.
Sirve de **referencia visual por plano** para que Codex construya cada plano en Blender.

- Flow: https://elevenlabs.io/app/flows/meKC9cfcbSVHzezbLyOw ("Katie 01 bus — storyboard (prueba)")
- Referencia de personaje usada en todos los nodos: la imagen de E7-P2 (nodo `PDILhfusnSw6ZIvrY0xS`).
- 51 planos (E1 y los planos sin imagen propia se resuelven en Blender). Un nodo por plano; el nodo tiene el id del plano en el prompt ("SHOT Ex-Py").
- `prompts.py` / `prompts.json`: versión larga de los prompts. Lo que se envió a ElevenLabs es una versión **abreviada** del mismo texto (mismo plano, mismas reglas: 9:16, cara 2D plana, sin marcas, zona segura abajo 18 % y derecha 14 %). El prompt exacto de cada imagen queda guardado en el flow.
- Coste: ~9.400 créditos (3 pruebas 571 + 29 × 153 + 22 en el último lote, 7 de ellos a precio completo 305 porque se acabaron los cupos con descuento).

## Cómo usarlo (Codex)
1. Rafael aprueba o marca los planos a rehacer en el flow.
2. Rafael descarga las aprobadas a `katie/episodios/01_bus/storyboard/img/<plano>.png` (la nube no puede descargar de elevenlabsusercontent.com).
3. Codex encuadra cada plano en Blender igualando la imagen: lente, altura de cámara, posición de personajes, gesto. El estilo manda `katie/identidad/identidad.json`; si la imagen contradice la identidad (pelo, colores), gana la identidad.
