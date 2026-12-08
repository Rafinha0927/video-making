# Plantilla de guion: historias de Katie

Copia este archivo como `guiones/NN_nombre.md`. Cada historia tiene una ficha, un guion plano por plano y notas de producción. Las normas visuales están en `katie/identidad/identidad.json` y el personaje en `katie/biblia/KATIE.md`.

## Ficha de la historia

Una frase que resuma la historia: quién quiere qué, qué se lo impide y cuánto dura.

| Campo | Valor |
| --- | --- |
| Título de trabajo | POV: … |
| Estilo | Comedia bizarra / romántica / de oficina / … |
| Formato | POV con texto en pantalla; cámara de cine con N planos desde tus ojos |
| Duración | 60–70 s, unos 60 planos (un corte cada ~1,1 s) |
| Idioma | Español |
| Papel de Katie | Desconocida / amiga / novia / compañera / esposa |
| Tú (espectador) | Quién eres; nunca se te ve la cara |
| Formato vertical | 1080 × 1920, 30 fps |

**Personajes:** Katie, tú y los extras, con una línea cada uno: qué hacen y si reaccionan o no al caos.

**Voces:** Katie no dice palabras, solo sonidos: `KATIE (sonido): «[furiosa] ¡Grrr!»`. La voz principal es el narrador en off, en segunda persona: `NARRADOR (en off): «Le abres. Lentamente.»`. Dicta tus acciones (tú obedeces) y comenta lo que pasa, sin narrar todo lo de Katie. El chiste es que ignoras o malinterpretas a Katie. Los extras hablan normal. Tú no tienes voz propia.

**Comedia:** escribe y revisa con la skill `comedy-writing`: la palabra graciosa al final, la regla de tres en los malentendidos, callbacks entre el principio y el final, y ni una palabra de más. El narrador va a 1,35×, unas 2,6 palabras por segundo; si pasa de unas 120 palabras en 65 s, recorta.

**Regla del humor:** qué tipo de golpe o chiste se permite en esta historia.

## Estructura (8 tiempos)

1. **Gancho (0–6 s):** Katie entra en la situación; texto POV en pantalla.
2. **Escalada (6–17 s):** el mundo es absurdo y nadie lo nota menos Katie.
3. **El deseo (17–23 s):** Katie quiere algo simple (bajarse, comer, irse a casa).
4. **El obstáculo (23–37 s):** tú, sin querer, se lo impides.
5. **El clímax (37–48 s):** el caos máximo; aquí va la cámara lenta principal (hasta dos por video).
6. **La explosión (48–54 s):** Katie pierde el control (insultos con pitido).
7. **El giro (54–61 s):** las consecuencias caen sobre Katie.
8. **Moraleja bizarra y bucle (61–65 s):** el último plano empalma con el primero.

## Guion plano por plano

Una tabla por escena. «POV» marca los planos vistos desde tus ojos (uno de cada siete u ocho, solo donde el espectador es parte del chiste). Escribe los planos en `NN_nombre_planos.json` y genera las tablas con `python3 katie/guiones/tabla_planos.py`, así los tiempos siempre suman bien.

### Escena 1 · Nombre (0–8 s)

| # | Tiempo | Plano | Acción | Diálogo / texto | Sonido |
| --- | --- | --- | --- | --- | --- |
| 1 | 0,0–2,0 | General / medio / primer plano / detalle / POV | Qué pasa | PERSONAJE: «…» o Texto: «…» | Efectos |

## Notas de producción

| Elemento | Qué hace falta | Se reutiliza |
| --- | --- | --- |
| Katie | Ropa del papel y caras nuevas, si las hay | Sí |
| Extras | … | … |
| Escenarios | … | … |
| Voces | … | … |
| Sonido | … | … |

**Riesgos:** clasificación infantil, violencia, insultos (ver `reglas_de_contenido` en la identidad).
