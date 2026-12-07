# Diseño: planos híbridos Blender + ElevenLabs y estimación de créditos

Fecha: 2026-12-07. Estado: **borrador para aprobación de Rafael**.

## Por qué
Hacer todo en Blender hace lenta la producción. Rafael quiere producir más rápido usando video generado donde más tiempo ahorra, con un gasto de créditos previsible y anotado en el roadmap.

## Objetivos
- Un modo de producción híbrido en `pipeline/ROADMAP.md`, reutilizable en cualquier episodio.
- Una tabla de costos aproximados por episodio en créditos de ElevenLabs.
- Una prueba barata con un plano de Armero antes de adoptarlo.

**No objetivos:** rehacer Armero, generar episodios completos con IA y usar video a video (opción B; queda para más adelante).

**Antigoles** (sería un fracaso aunque funcione): que los personajes cambien de cara entre planos, que se rompa la identidad "Tinta y ámbar", o que se gaste sin un presupuesto aprobado.

## Enfoques considerados
- **A. Imágenes clave como referencia para Blender.** Barato, pero la animación sigue siendo toda de Blender y el ahorro de tiempo es pequeño.
- **B. Borrador en Blender terminado con video a video.** Es el que más tiempo ahorra, pero no está probado y hay riesgo de inconsistencias.
- **C. Reparto por tipo de plano.** Elegido por Rafael, con las imágenes clave de A como apoyo. Ya funcionó en Armero (planos 06 y 11 de Seedance) y tiene costo predecible.

## Diseño (decidido)
1. **Reparto por plano.** Al desglosar el guion (etapa 02), Claude Code marca cada plano en `manifest.json` como `"motor": "blender"` o `"motor": "ia"`.
   - Van en **Blender** los planos con personajes que se repiten o con continuidad.
   - Van con **IA** los de naturaleza, desastres, multitudes o agua, fuego y lodo, sin personajes reconocibles en primer plano.
2. **Imágenes clave (de A).** En la etapa 05, Claude Code genera con ElevenLabs (Nano Banana) una imagen clave por plano. Codex la usa como referencia de encuadre y luz en Blender.
3. **Planos de IA.** Codex renderiza en Blender una imagen fija 9:16 de cada plano de IA, con el look de `look.py`. Claude Code la usa como `start_frame` del modelo de video.
4. **Codex nunca llama a ElevenLabs.** Todo pasa por Claude Code y por git:
   - Codex entrega su imagen fija en su rama.
   - Claude Code genera, descarga el clip en `episodes/<slug>/video/<id>.mp4` junto a un `.json` de procedencia, revisa la duración y la cadencia, y lo integra en el montaje.

## Decisiones de Claude Code (Rafael puede corregirlas)
- **Modelos:**
  - Kling 2.5 Turbo para planos finales,
  - LTX-2 Fast para borradores,
  - Seedance 2.5 solo para un plano especial, con aprobación aparte.
  - Se confirma o se cambia después de la prueba.
- **Configuración:** 9:16, sin audio generado (el audio lo pone nuestro pipeline) y una sola toma por llamada.
- **Duración:** se genera la duración más corta que permita el modelo y que cubra el plano, y se recorta en el montaje.
- **Presupuesto:** cada episodio lleva en `estado.json` su presupuesto aprobado y lo gastado. Si un plano falla 2 veces, vuelve a Blender o se simplifica, sin seguir intentando.

## Estimación de créditos que irá al roadmap
Calculada con presupuestos previos (`estimate_only`) el 2026-12-07, para un episodio de unos 70 s con 14 planos. Es orientativa: en la prueba, el cobro real de un efecto fue un tercio del presupuesto previo.

| Pieza | Créditos aprox. |
|---|---|
| Audio: voz con 2 tomas, música, unos 20 efectos y doblaje EN | 6.000–8.000 |
| Imágenes clave (14 planos × 2) | ~5.600 |
| **Híbrido C** (4–6 planos de IA con Kling 2.5 Turbo, repeticiones incluidas) | 10.000–25.000 |
| **Episodio híbrido completo** | **~22.000–39.000** |
| Referencia: todo con IA, con LTX-2 Fast / Veo Lite / Kling Turbo | ~58.000 / ~63.000 / ~97.000 |
| Referencia: todo con IA en Seedance 2.5 | ~455.000 (no viable) |

Plan Creator: unos 128.600 créditos al mes, es decir, unos 3 a 5 episodios híbridos al mes.

## Prueba (necesita autorización aparte)
Plano 05 de Armero (erupción):
1. Codex renderiza una imagen fija, sin tocar los archivos de Armero.
2. Claude Code la anima con Kling 2.5 Turbo y con LTX-2 Fast (unos 4.000 créditos).
3. Comparación lado a lado con la versión de Blender.

El resultado de la prueba define los modelos por defecto.

## Lo que queda para quien lo construya
- La redacción final del roadmap.
- El campo `motor` en `manifest.example.json`.
- La validación de `motor` en `audio.py`.
- El procedimiento de video paso a paso en `pipeline/README.md`.
