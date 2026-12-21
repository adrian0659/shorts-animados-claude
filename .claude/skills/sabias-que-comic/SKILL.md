---
name: sabias-que-comic
description: >-
  Crea shorts verticales narrados de cómic estilo «¿Sabías que...?» (como «¿Sabías que Battle Beast tuvo
  una hija? | Invincible» de El ojo del Geek): un dato curioso de un personaje de cómic contado en 40-60 s,
  con viñetas del cómic sobre un fondo desenfocado, cortes rápidos, golpes en el gancho y en el giro, voz
  narrando y música baja. Úsala cuando pidan «un short de ¿sabías que...?», «un video de curiosidades de
  cómics», «otro video como el de Battle Beast / Invincible», «cuenta este cómic en un short» o den un
  personaje/cómic y un dato. Hace guion, voz (ElevenLabs), plan de tomas, render y título/descripción.
---

# Shorts «¿Sabías que...?» de cómic

Formato de referencia: **«¿Sabías que Battle Beast tuvo una hija? | Invincible #invincible #comics #shorts»**.
Vertical 9:16, una viñeta del cómic grande en el centro y la misma viñeta desenfocada y oscurecida de fondo,
cortes cada 1.5–3 s al ritmo de la voz, una sola voz narrando de corrido, música tensa baja.

El motor ya existe en este paquete: `comic/motor_comic.py` (render) y `comic/paneles.py` (detecta viñetas).
Los proyectos anteriores en `proyectos/` (venom, dogpool, doom, xmen…) son ejemplos reales de guion y plan.

Habla siempre en español sencillo y pregunta una cosa a la vez si la persona es principiante.

## 0. Preparar (una vez)
```
pip install pillow numpy faster-whisper
```
Más `ffmpeg` (y `pdfimages` de poppler-utils si el cómic viene en PDF). Compruébalo antes de empezar.

## 1. Elegir el dato
Pide el personaje/cómic, o propón **5 ideas** con esta forma: personaje conocido + dato que casi nadie sabe
y que se pueda **mostrar con viñetas** (familia secreta, muerte olvidada, versión alternativa, poder raro,
traición, origen distinto al de la serie/película). Prioriza personajes que estén de moda por una serie o
película (Invincible, The Boys, Marvel, DC), porque eso es lo que se busca.

Necesitas las **páginas del cómic** (JPG/PNG/PDF/CBZ). Las aporta la persona: pídelas o un enlace de descarga.
No inventes páginas ni generes ilustraciones con IA haciéndolas pasar por el cómic. Recuerda que los cómics
tienen derechos de autor y que publicar es responsabilidad de quien sube el video.

Crea la carpeta `proyectos/<nombre>/` con `paginas/` dentro.

## 2. Guion (40–60 s, 120–160 palabras)
Copia `plantillas/guion.md` a `proyectos/<nombre>/guion.md` y llénalo. Estructura:

1. **Gancho (0–3 s)**: la pregunta del título, palabra por palabra: «¿Sabías que Battle Beast tuvo una hija?».
2. **Contexto (1 frase)**: quién es el personaje en una línea, para quien solo vio la serie.
3. **Historia (6–10 frases cortas)**: en orden, en pasado, cada frase = una viñeta que la muestre. Cita
   1–2 diálogos del cómic traducidos («Jamás te olvidaré. Al menos no por ahora.»).
4. **Giro**: el detalle más fuerte, guardado para el final.
5. **Cierre (1 frase)**: remate o pregunta para comentarios: «¿Crees que debería aparecer en la serie?».

Reglas: frases de 6–15 palabras, verbos fuertes, nada de «en este video», sin decir el nombre del canal de
referencia, nombres en su forma más conocida en español. Revisa que **cada dato salga en el cómic**: si no
estás seguro de algo, dilo y pregúntale a la persona; no inventes hechos del canon.

Muestra el guion y espera la aprobación antes de generar la voz.

## 3. Voz
- Si la persona trae su voz, guárdala como `proyectos/<nombre>/voz.mp3`.
- Si no, genérala con ElevenLabs (`creative_generate_speech`): elige la voz con `creative_list_voices`
  (en proyectos anteriores se usó una voz guardada llamada «Cómics» y «Ace Adams - Dynamic»); voz grave,
  narración enérgica, español latino, 3.2–3.8 palabras por segundo. El texto debe ser **exactamente** el
  guion aprobado. Genera una sola toma, descárgala a `voz.mp3` y anota en `guion.md` el flow_id,
  session_id y generation_id (así se puede volver a bajar sin pagar, ver `proyectos/RECONSTRUIR.md`).
- Música (opcional): un loop tenso/épico sin voz en `musica.mp3`; el motor la baja cuando se habla.

## 4. Viñetas
```
python3 comic/paneles.py proyectos/<nombre>/paginas/*.jpg
```
Saca fotos numeradas de cada viñeta en `salida/paneles/`. Míralas para elegir qué viñeta va con cada frase.
Si la detección falla en una página, usa `"caja_rel": [x0, y0, x1, y1]` (fracciones 0–1 de la página).

### Sangre suavizada (opcional)
Si el cómic es muy sangriento, oscurece la sangre antes de armar el plan:
```
python3 comic/sin_sangre.py proyectos/<nombre>/paginas/*.jpg      # → proyectos/<nombre>/paginas_suaves/
```
El rojo carmesí pasa a un tono oscuro sin color (como sombra de tinta); pelo rojo, rosas y pieles casi no
cambian. Revisa un antes/después y usa `paginas_suaves/` en el plan. Dile a la persona que esto baja lo
gráfico de la imagen, pero que no garantiza que YouTube o TikTok no restrinjan el video: las plataformas
juzgan la violencia por todo el contenido, no solo por el color.

## 5. Plan de tomas
Copia `plantillas/plan.json` a `proyectos/<nombre>/plan.json` (si no hay música, borra `"musica"` y `"vol_musica"`). Claves:
- `"encuadre": "completo"` — **siempre** en este formato: la viñeta se ve entera (cabezas y pies) sobre su
  copia desenfocada y oscurecida, igual que el video de referencia.
- Una toma por frase del guion: `"texto"` igual a la frase (Whisper sincroniza los cortes solo).
- `"img"` + `"panel"` (número de paneles.py) o `"caja_rel"`.
- `"vinetas": [...]` para repartir 2–3 viñetas en una frase larga (corte cada 1.5–3 s).
- `"mov"`: `zoom_in` en caras y emociones, `pan_der`/`pan_izq` en viñetas anchas de acción, `zoom_out` en
  revelaciones, `pan_abajo` en viñetas altas.
- `"impacto": true` en el gancho, en los golpes y en el giro final (entra más cerca y tiembla).
- Gancho: la viñeta más impactante del personaje (ej. cara ensangrentada, pose de pelea), no la portada.

## 6. Revisar y renderizar
```
cd proyectos/<nombre>
python3 ../../comic/motor_comic.py plan.json --fotos   # hoja: una foto por toma
python3 ../../comic/motor_comic.py plan.json           # MP4 1080x1920, 30 fps, voz a -14 LUFS
```
Mira la hoja antes del render: que cada toma muestre lo que dice la frase y que no se corten caras.
Si las viñetas salen demasiado recortadas, baja `MIN_ANCHO` (ej. `MIN_ANCHO=0.28`).
Comprueba con `ffprobe` que el MP4 tiene imagen y audio y que dura 40–60 s. Para YouTube horizontal usa
`"formato": "horizontal"`.

## 7. Publicación
Entrega en `proyectos/<nombre>/publicacion.md`:
- **Título** con la fórmula: `¿Sabías que <personaje> <dato>? | <Serie/cómic> #<serie> #comics #shorts`
  (máx. ~70 caracteres antes de los hashtags). Da 3 opciones.
- **Descripción**: 2 líneas con el dato, el cómic de origen (título, número, autores) y una pregunta.
- **Hashtags**: #<personaje> #<serie> #comics #marvel/#dc #sabiasque #shorts.
- **Portada**: la viñeta del gancho, con el bocadillo de diálogo visible si lo tiene.

## 8. Guardar
Los MP4 pesan mucho: súbelos al repositorio de videos como archivos de una Release (hasta 2 GB) o con Git
LFS, no en un commit normal (GitHub rechaza archivos de más de 100 MB). Guarda en el repo de la skill solo
`guion.md`, `plan.json` y `publicacion.md`.
