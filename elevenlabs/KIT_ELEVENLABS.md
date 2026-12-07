# Kit de producción en ElevenLabs: "La noche de Armero" (guion de ~65 s)

Flujo: **referencias → imagen de cada plano (Nano Banana 2) → animar esa imagen como cuadro inicial (Seedance 2.5 o Kling 3.0) → montaje en Studio**.
Los prompts van en inglés porque los modelos de imagen y video los siguen mejor. La voz, los subtítulos y el texto en pantalla van en español.

---

## 1. Bloque de estilo (pégalo al final de TODOS los prompts de imagen)

```
Style: stylized 3D animated short film, toon-shaded tactile materials (wood grain, whitewashed plaster, brass), bold dark ink outlines (#211514), characters are flat 2D cutout figures with thick outlines and two-tone shading, warm amber key light (#FFAC48) with ivory highlights (#FFE3B6) against petrol-blue shadows (#123544), soft atmospheric depth, cinematic composition, vertical 9:16, no text, no letters, no watermark.
```

**Referencias de estilo que subes siempre:** `identidad/radio-v3.png` y `identidad/armero-concepto.png`.

---

## 2. Personajes: crea primero sus hojas y úsalas en cada plano

Paso 1. Sube `elevenlabs/personajes/andres_hoja.png` (renderizada desde `radio-v3.blend`) y genera con Nano Banana 2 la hoja de cada personaje que falta, usando a Andrés como referencia de estilo.
Paso 2. Guarda cada hoja y súbela como referencia en todos los planos donde aparezca ese personaje.

**Andrés** (ya existe en `andres_hoja.png`): 16 años. Cabeza redonda marfil con contorno grueso, pelo castaño oscuro con flequillo lateral, cejas expresivas, chaqueta mostaza (#F5A400) ovalada con 4 botones de latón, brazos y piernas finos tipo palito, pantalón azul marino y botas oscuras redondeadas.

**Papá**
```
Character sheet, same style and proportions system as the reference boy: the boy's father, adult man about 1.3x taller than the boy with broad shoulders and upright adult posture, round ivory head with thick ink outline, short greying brown hair, thick dark mustache, round thin glasses, light blue button-up shirt with brass buttons, dark trousers, calm confident smile. Front view, three-quarter left, three-quarter right, and 4 expressions (calm smile, laughing, worried, shocked). Plain warm beige background.
```

**Sofía**
```
Character sheet, same style as the reference boy: his little sister, about 8 years old, about 0.7x the boy's height, round ivory head with thick ink outline, black bob haircut with a small pink bow, simple pink dress, thin stick legs, short steps. Front view, three-quarter left, three-quarter right, and 4 expressions (curious, scared, crying softly, exhausted). Plain warm beige background.
```

**El cura**
```
Character sheet, same style as the reference boy: an older village priest, same height as an adult, round ivory head with thick ink outline, short grey hair, round glasses, black cassock with white clerical collar, holding a small hand megaphone. Front view, three-quarter left, three-quarter right, and 3 expressions (calm reassuring, speaking firmly, worried). Plain warm beige background.
```

**Vecinos (3 o 4):** pide variaciones con el mismo sistema (ropa en ocre, verde oliva y azul gastado; sombreros y pañoletas de campo) y guárdalas como hoja.

---

## 3. Lista de planos

La duración es aproximada. Se ajusta cuando esté la voz nueva: cada plano debe empezar 0 a 3 cuadros antes de su frase.
Columnas: **Imagen**, el prompt de Nano Banana 2 más el bloque de estilo. **Movimiento**, el prompt corto de Seedance o Kling con la imagen como cuadro inicial. **Refs**, las referencias a subir.

| # | Frase de la voz | Seg | Imagen | Movimiento | Refs |
|---|-----------------|-----|--------|------------|------|
| 1 | "Si esta noche le haces caso a la radio… no vas a volver a ver tu pueblo." | 4 | Extreme close-up of a 1980s wooden radio dial glowing amber, window reflection sliding across the glass; the boy's worried eyes visible softly behind on the right side of frame; cozy 1985 Colombian living room, wooden window with iron bars | Slow push-in on the dial, then rack focus to the boy's eyes as he leans closer | radio-v3, Andrés |
| 2 | "Armero, trece de noviembre de 1985." | 3 | Aerial three-quarter view of a small Colombian town at afternoon: white colonial church with a side clock tower and a rear dome, red clay tile roofs, mango trees, green Andean hills, grey ash haze in the sky | Slow descending drone move toward the church tower | foto iglesia, armero-concepto |
| 3 | "Llueve ceniza del Nevado del Ruiz." | 3 | Town plaza at 3 pm, fine grey volcanic ash falling against a dark shaded doorway, villagers looking up, the distant snowy volcano faintly visible | Ash flakes drift down, villagers slowly turn their heads up | vecinos, armero-concepto |
| 4 | "La radio y el cura repiten lo mismo: calma, quédense en sus casas." | 4 | Low angle: a megaphone on the church facade, then the priest below addressing a small crowd, calm reassuring gesture, open sky above his head | Camera tilts down from the megaphone to the priest raising his hand | cura, vecinos, iglesia |
| 5 | "Andrés se mira las manos, grises de ceniza." | 3 | Close-up of the boy's open hands covered in grey ash, his worried face softly out of focus behind | Rack focus from ash particles to his fingers, ash falls off slowly | Andrés |
| 6 | "Su papá se ríe: es ceniza, mijo. El volcán está a cuarenta y ocho kilómetros." | 5 | Medium shot in a house doorway: father (much taller) laughing calmly with a hand on the boy's shoulder, the boy looking up unsure; red flower pots | Father laughs and pats the shoulder, boy glances toward the mountains | papá, Andrés |
| 7 | "Nueve y nueve. El volcán explota…" | 3 | Night: Nevado del Ruiz crater erupting, an irregular crater profile, glowing ash column rising and covering part of the glacier, dark storm clouds | Ash column surges upward, lightning flickers inside the cloud | armero-concepto |
| 8 | "…y nadie lo oye. La tormenta tapa el ruido." | 3 | Rainy night street of the town, lightning reveals wet cobblestones and the church, warm windows | One lightning flash lights up the street, heavy rain | iglesia |
| 9 | "Se va la luz. La radio se calla." | 3 | The living room at night: the radio dial glowing amber with the boy beside it, cold blue moonlight from the window | The amber dial and its reflection go dark at once, only cold blue light remains on the boy's eyes | radio-v3, Andrés |
| 10 | "Allá arriba, la roca ardiente derrite el glaciar." | 4 | High mountain glacier edge with blue ice cracks and dark ash on top, meltwater starting to run | The ice edge collapses and meltwater gushes downhill | armero-concepto |
| 11 | "El agua arrastra ceniza, barro y piedras, y baja por los cañones a más de 50 km/h." | 6 | Deep green Andean canyon seen from above, a brown mudflow front carrying rocks and a single uprooted tree trunk | Follow the tree trunk as the mud front rushes down the canyon | armero-concepto |
| 12 | "Se llama lahar. Y en el camino… crece." | 4 | Same canyon bend, mud level much higher, swallowing shoreline vegetation, same flow direction as previous shot | The mud rises along the banks, trees on the shore disappear | plano 11 como cuadro inicial |
| 13 | "Once y media. Un rugido. Los vecinos creen que es una creciente." | 5 | Rainy night street, villagers and the father under umbrellas casually chatting, suddenly turning heads toward a distant sound | Everyone turns at once toward the dark end of the street | papá, vecinos |
| 14 | "Andrés no espera: toma a Sofía de la mano… y corre." | 5 | The boy grabbing his little sister's hand on a wet cobblestone street at night, both starting to run uphill, mud glow far behind | Tracking shot from the front: the two run hand in hand, feet hitting the ground, rain | Andrés, Sofía |
| 15 | "Al amanecer, Armero ya no estaba." | 4 | Pale dawn on a hill: the boy and his sister sitting, exhausted, dirty clothes, looking at a wide grey mud plain where the town was | Static camera, only mist moving and a slow breath | Andrés, Sofía |
| 16 | "Más de veinte mil personas murieron." | 3 | Wide empty mud plain at dawn, broken roofs and tree trunks half buried, ash-grey sky | Very slow pull-back, no other movement | armero-concepto |
| 17 | "Semanas antes, un mapa de riesgo lo había advertido." | 4 | Old paper hazard map on a wooden table: Nevado del Ruiz at top, river path, a town circled in red inside the mudflow zone, the full map visible | Slow push-in toward the red circle | – (marcar en Studio como "Recreación") |
| 18 | "Esa noche, la única forma de salvarse… era no hacerle caso a la radio." | 5 | Exactly the same framing as shot 1: the radio dial close-up, now dark and silent in pale morning light | Very slow push-in that ends at the same size and position as the first frame (for the loop) | plano 1 como cuadro final |

Total aproximado: 71 s. Con la voz real quedará cerca de 65 s, recortando colas de los planos.

---

## 4. Montaje en Studio

- **Voz:** "Narrador de marca", Eleven v3, guion con etiquetas.
- **Música y efectos:** los prompts que ya tienes. Música unos 6 dB por debajo de la voz y silencios en "nadie lo oye", en "Un rugido" y al final.
- **Subtítulos con el estilo de la guía:**
  - Montserrat Black, relleno marfil y contorno de tinta.
  - Una palabra en ámbar.
  - 2 a 4 palabras por bloque.
  - Siempre al 70 % de la altura.
  - Sin subtítulo encima de las cifras ni del mapa.
- **Exportación:** 1080x1920, 30 fps.

## 5. Reglas para ahorrar créditos
1. Genera primero **todas las imágenes** y revísalas juntas en una hoja antes de animar nada.
2. Anima solo los planos con imagen aprobada. Usa clips de 4 a 6 s, no más largos de lo necesario.
3. Si un plano sale mal dos veces, cambia el prompt en vez de insistir.
4. Antes de publicar, verifica las cifras: más de 20.000 muertos, 48 km, más de 50 km/h, 9:09 p. m. y 11:30 p. m.
