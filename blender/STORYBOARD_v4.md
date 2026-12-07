# Storyboard v4 · "La noche de Armero" (cuenta atrás + gancho de la paradoja)

Guion: `guion/v4_cuenta_atras.txt`. Voz final: `voice/voz_v4.mp3` (ElevenLabs v4, "PaulLP Storyteller", 68,7 s).
Imágenes de referencia: lienzo de ElevenLabs "Armero v4 · prueba cuenta atrás". Rafael las descarga a `referencias/storyboard_v4/pNN.png`.
Regla: la imagen es **guía de encuadre, luz y acción**, no se copia al píxel. Todo usa `look.apply(scene)` de B1 (aprobado). Avanzar antes que pulir.
Tiempos **exactos** (voz `voice/voz_v4.mp3`, 68,7 s; video 70 s): `work/shots_v4.json` en cuadros a 30 fps. Cada corte cae 3 cuadros antes de la primera palabra del plano. Subtítulos: `work/subtitulos_v4.srt`.

Leyenda de "Cómo en Blender":
- **3D**: se construye en la escena 3D.
- **Placa**: la imagen de ElevenLabs va como fondo lejano en un plano detrás de la escena 3D (volcán, cielo, horizonte). Ahorra modelado.
- **Reuso**: ya existe en `blender/assets/radio-v3.blend`.

| # | Seg (aprox.) | Frase | Ref | Cómo en Blender | Cámara |
|---|---|---|---|---|---|
| 1 | 0.0–7.0 | "Un volcán a cuarenta y ocho kilómetros borró un pueblo entero. Y un mapa ya lo había advertido." | p01 mapa | 3D: pared encalada + mapa (textura plana con zona roja). Volcán por la ventana = **placa** | Empuje lento al mapa, la zona roja "se llena" |
| 2 | 7.0–14.9 | "Armero, tres de la tarde. Cae ceniza. Andrés… la sacude del cuaderno de su hermana Sofía." | p02 ceniza + `identidad/armero-concepto.png` | 3D: porche, mesa, Andrés y Sofía (recortes). Ceniza = partículas. Calle de fondo = **placa** | Plano medio, leve paneo. Texto en pantalla "3:00 PM" |
| 3 | 14.9–19.0 | "La radio repite: calma, quédense en sus casas." | — | **Reuso** radio-v3 | Primer plano del dial ámbar |
| 4 | 19.0–22.0 | "Su papá se ríe: es ceniza, mijo." | p03 papá | 3D: papá nuevo (recorte, mismo sistema que Andrés) junto a la radio | Dos personajes, Andrés preocupado |
| 5 | 22.0–28.2 | "Nueve y nueve de la noche. El Ruiz hace erupción. Nadie lo oye: está lloviendo." | p07 erupción | 3D: calle de noche con lluvia y ventanas ámbar. Resplandor naranja del volcán = **placa** | Gran plano fijo con lluvia. "9:09 PM" |
| 6 | 28.2–36.1 | "Allá arriba, el fuego toca el hielo. El glaciar se derrite. El agua arrastra ceniza, piedras, árboles enteros." | p04 glaciar | 3D simple: cono con casquete blanco, el blanco se vuelve marrón (material animado), cinta de lodo que crece hacia el cañón | Descenso aéreo continuo siguiendo el agua |
| 7 | 36.1–41.1 | "En el cañón, la ola alcanza treinta metros: un edificio de diez pisos." | p08 escala | 3D: frente de lodo + edificio fantasma de 10 pisos + personita para escala. **Plano clave** | Contrapicado, el lodo sube hasta igualar el edificio |
| 8 | 41.1–43.1 | "Y baja directo hacia Armero." | p09 salida del cañón | 3D: lodo saliendo del cañón hacia la cuadrícula de luces del pueblo (luces = puntos ámbar) | Cenital, el lodo avanza hacia abajo |
| 9 | 43.1–45.8 | "Se va la luz. La radio se calla." | — | **Reuso** radio-v3, apagar luces ámbar de golpe | Mismo encuadre del plano 3, todo azul |
| 10 | 45.8–50.3 | "Pasadas las once. Un rugido. Los vecinos creen que es el río." | p10 vecinos | 3D: calle + 3 vecinos recorte con linternas + Andrés | Plano medio, todos miran al fondo. "11:00 PM" |
| 11 | 50.3–54.2 | "Andrés no pregunta. Agarra a Sofía y corre hacia la loma." | p05 huida | 3D: camino en pendiente, Andrés tira de Sofía (animación de recortes) | Travelling hacia atrás delante de ellos |
| 12 | 54.2–57.3 | "Detrás de ellos, el lodo sube hasta los techos." | p11 techos | 3D: fila de casas + plano de lodo que sube hasta las tejas; torre de la iglesia | Vista algo cenital, el lodo sube |
| 13 | 57.3–62.7 | "Al amanecer, Armero ya no existía. Más de veinte mil personas murieron." | p12 loma + p06 | 3D: loma con Andrés y Sofía de espaldas; llanura de lodo gris; torre. Volcán lejano = **placa** | Fijo, luz marfil de amanecer |
| 14 | 62.7–70.0 | "El mapa que lo advertía se había publicado semanas antes. Nadie lo escuchó." | p06 mapa en el lodo | 3D: el mismo mapa del plano 1, medio enterrado, junto a la radio llena de lodo | Empuje lento al mapa; cierre en negro |

## Notas de material
- p08 (escala de la ola) añadida: el edificio fantasma es la clave del plano; la personita de abajo puede ser Andrés.
- **Decisión de Rafael (2026-12-07):** `referencias/storyboard_v4/clips/c4_lahar.mp4` y `c5_huida.mp4` (Seedance) **entran al montaje tal cual** en los planos 6 y 11. Codex **no** construye esos dos planos en Blender. Claude Code los monta (escalado a 1080x1920, recorte de c5 a 3,87 s).
- `referencias/storyboard_v4/hoja.jpg`: todas las imágenes en una hoja.

## Decisión de Rafael (2026-12-07)
Los planos 2.5D de Claude Code (`blender/assets/capas.py`) se descartan. Todos los planos salvo 06 y 11 los anima Codex en Blender.

## Personajes nuevos a crear (mismo sistema de recorte que Andrés)
Sofía (8 años, bob negro, moño y vestido rosa), papá (bigote, gafas redondas, camisa azul claro), 3 vecinos. Prompts de hoja en `elevenlabs/KIT_ELEVENLABS.md`.

## Orden sugerido para Codex
1. Planos 1, 3, 9, 14 (reusan radio y mapa: rápidos).
2. Planos 6, 7, 8, 12 (el lahar: lo más importante para la historia).
3. Planos 2, 4, 5, 10, 11, 13 (personajes).
Una imagen fija por plano a 540x960 para revisión antes de animar.
