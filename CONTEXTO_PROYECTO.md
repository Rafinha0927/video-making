# Contexto del proyecto: canal de Shorts animados (para Codex)

Lee este archivo primero y después `HANDOFF.md` (detalles técnicos y lista de fallos).

## 1. El objetivo
Rafael está creando una marca de videos cortos verticales (YouTube Shorts, Instagram Reels y TikTok), hechos 100 % con animación o IA.
- **Contenido:** historias curiosas y reales, no repetitivas ni vacías. Cada video gira alrededor de **un personaje** que refleja al espectador o le provoca un sentimiento.
- **Inspiración de formato:** canales como Zack D. Films y sobre todo **Ricks Clips** ("Why Astronauts Can't Flush in Space", "The Strangest Tree of World War I"). Tienen personajes 2D tipo "frijol" con cabeza redonda dentro de mundos 3D muy detallados, una narración en segunda persona y subtítulos palabra por palabra.
- **Regla de originalidad:** se puede usar el mismo tipo de formato y estilo, pero los personajes, las historias y las tomas son propios. No se copian personajes ni videos de otro canal. Esto también importa para la monetización, por las reglas de YouTube contra el contenido no original o repetitivo.
- **Idioma:** el primer video está en español. Se habló de hacer versiones en inglés por el mejor RPM.

## 2. Investigación ya hecha
Hay un documento con formatos virales, monetización, riesgos de políticas, nichos, identidad de marca, un banco de 20 ideas y el guion de este video: "Contenido viral animado e IA: nichos y marca". Datos clave:
- Las reglas de YouTube sobre contenido no auténtico o repetitivo (julio de 2026) y los cambios del Programa de Socios (febrero de 2027) premian el contenido original y narrado.
- TikTok Creator Rewards no está disponible en Colombia.

## 3. El video actual: "La noche de Armero"
La tragedia de Armero (Tolima, Colombia, 13 de noviembre de 1985), contada a través de **Andrés** (16 años, ficticio).
Estructura, copiada de la *estructura* de Ricks Clips y no de su contenido:
1. gancho en segunda persona,
2. la regla ("quédense en sus casas"),
3. el que duda (el papá),
4. la consecuencia,
5. explicación científica (glaciar → lahar),
6. el desenlace,
7. un final que conecta con el inicio para que el video se repita en bucle.

Guion final (voz de ElevenLabs, en `voice/voice.mp3`, 95 s):
> Si esta noche haces lo que dice la radio, nunca vas a volver a ver tu pueblo.
> Armero, trece de noviembre de mil novecientos ochenta y cinco. Desde las tres de la tarde cae ceniza del Nevado del Ruiz. Pero la radio y el cura repiten lo mismo: calma, quédense en sus casas.
> Andrés se mira las manos llenas de ceniza. Su papá se ríe: es ceniza, mijo. El volcán está a cuarenta y ocho kilómetros. ¿Qué nos va a hacer?
> Nueve y nueve de la noche. El volcán hace erupción. Nadie lo oye: la tormenta tapa el ruido. Se va la luz, y la radio se queda muda.
> ¿Cómo puede un volcán tan lejano llegar hasta aquí? En la cima hay un glaciar. La roca ardiente lo derrite, y el agua se mezcla con ceniza, barro y piedras. Eso es un lahar: un río de concreto líquido que baja por los cañones a más de cincuenta kilómetros por hora. Y en el camino, crece.
> Once y media de la noche. Un rugido. Los vecinos creen que es una creciente. Andrés no espera: toma a Sofía de la mano y corre hacia lo alto.
> Al amanecer, Armero ya no estaba. De sus veintinueve mil habitantes, más de veinte mil murieron. Semanas antes, un mapa de riesgo ya marcaba al pueblo en la zona del lodo.
> Esa noche, la única forma de salvarse era no hacer caso a la radio.

Personajes, todos originales:
- **Andrés:** chaqueta amarilla, pantalón azul, pelo oscuro.
- **Papá:** hoy parece un niño; hay que hacerlo más alto y con aspecto de adulto.
- **Sofía:** su hermana menor, de rosado.
- **El cura**, y vecinos variados.

## 4. Lo que ya está hecho
- **Video v1 renderizado:** `out/armero.mp4` (1080x1920, 30 fps, 95 s). No va incluido en el zip por tamaño; se puede regenerar.
- **Motor:** three.js dentro de Chrome sin pantalla (Playwright). Personajes dibujados en canvas como tarjetas 2D, con contorno de tinta y materiales toon.
- **Tiempos:** se calcularon por los silencios de la voz (`work/shots.json`). No hubo transcripción con tiempos por palabra.
- **Audio:** música y efectos sintetizados con Python. Música a −6 dB respecto a la voz y efectos a −6,2 dB. Volumen total −15,6 LUFS. La voz nunca se edita.
- **Revisión cuadro por cuadro:** encontró 15 fallos y mejoras, listados en `HANDOFF.md`. Las capturas `referencias/s0..s3.jpg` muestran cómo se ve hoy.

## 5. Hacia dónde ir
- **Nivel visual:** Rafael quiere acercarse a sus referencias (`referencias/ref_*.png`): madera con relieve, nubes volumétricas, luz cinematográfica, escenarios llenos de objetos. Ese nivel probablemente pide un motor 3D real (Blender/Unreal) con modelos y texturas. Si trabajas en su PC con Blender, considera migrar los escenarios ahí y mantener los personajes como tarjetas 2D.
- **Entorno a mejorar:**
  - **La iglesia:** basada en la foto real de Armero, con fachada blanca, torre cuadrada con reloj y cúpula.
  - **La radio:** de los años 80, que "hable" en el gancho.
  - **El Nevado del Ruiz:** con cráter, glaciar que se derrite y columna de ceniza.
  - **El lahar:** un cañón con relieve y un río de lodo que crece y arrastra escombros hasta cubrir el pueblo.
- **Audio con ElevenLabs:** ya se le dieron a Rafael los prompts de música y de 13 efectos. Si los sube, reemplazan a los sintetizados manteniendo los mismos niveles de mezcla.
- **Pendiente de decidir:**
  - subtítulos palabra por palabra, estilo Ricks Clips;
  - recortar el guion a unos 60 s para Shorts;
  - una versión en inglés.

## 6. Cómo trabajar
- Antes de cada render completo (unos 15 min), renderiza imágenes fijas de cada escena, arma una hoja de contacto y muéstrasela a Rafael para que apruebe el look.
- La imagen se sincroniza con la voz, nunca al revés.
- Responde a Rafael en español.
