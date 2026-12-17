---
name: versus-comics
description: >-
  Crea shorts verticales «¿Quién ganaría?» de cómics (formato versus, como los de batallas de
  personajes: Battle Beast vs Thragg, Hulk vs Thor…): una voz en español compara a dos personajes
  mientras la cámara recorre las viñetas del cómic, con portada VS, fichas de estadísticas,
  cara a cara y veredicto con el ganador. Úsala cuando pidan «un video de quién ganaría», «un versus»,
  «X vs Y», «pelea entre personajes de cómic», «batalla de personajes» o quieran replicar ese tipo de
  shorts. Incluye guion, voz (ElevenLabs), plan de tomas, tarjetas, render MP4 1080x1920 y título con hashtags.
---

# Versus de cómics «¿Quién ganaría?»

Short vertical (9:16, 1080x1920, 30 fps) de 45–75 s. Formato: una sola voz narrando rápido y con
emoción, viñetas del cómic a pantalla completa con paneos y acercamientos, cortes secos cada 1.5–3 s,
sacudidas en los golpes y música épica baja. Encima de eso, cuatro tarjetas propias que dan la
identidad «versus»: **portada VS**, **ficha** de cada personaje, **cara a cara** y **veredicto**.

Todo es Python + ffmpeg, sin generadores de video con IA. El motor es el mismo de los shorts de cómic
(`motor_comic.py` + `paneles.py`); esta skill agrega el guion versus y las tarjetas (`scripts/tarjetas.py`).

## Rutas
- Skill instalada: `~/.claude/skills/versus-comics/` → motor en `scripts/motor_comic.py`, tarjetas en
  `scripts/tarjetas.py`, fuente cómic en `fuentes/`.
- Dentro del repo `shorts-animados-claude`: la skill vive en `versus/` y el motor en `comic/`.
  `versus/instalar.sh` copia todo junto a `~/.claude/skills/versus-comics/`.
Abajo, `$SK` = carpeta de la skill instalada (o `versus/` del repo, con el motor en `../comic/`).

## Instalar (una vez)
```
pip install pillow numpy faster-whisper     # y ffmpeg (más pdfimages si el cómic viene en PDF)
```

## Proceso
Habla en español sencillo; si la persona es principiante, una pregunta a la vez.

### 1. Elegir el duelo
Pide los dos personajes (o propone 5 duelos atractivos de la misma franquicia o cruzados). Conviene
que hayan **peleado de verdad en un cómic** (la historia es la pelea) o que tengan hazañas claras para
comparar. Averigua en qué números aparece la pelea o las hazañas (búscalo en la web si hace falta) y
pide a la persona las páginas: JPG/PNG, ZIP o PDF (`pdfimages -j archivo.pdf paginas/p`). Nunca las
descargues de sitios piratas: las aporta la persona.

### 2. Guion (130–180 palabras, ~3.3 palabras/s)
Estructura fija, una frase = una toma:
1. **Gancho (0–3 s)**: «¿Quién ganaría en una pelea: X o Y?» → tarjeta `vs`, `"impacto": true`.
   Variante: una frase polémica («Thragg es el viltrumita más fuerte… pero Battle Beast no le tiene miedo»).
2. **Personaje A (10–15 s)**: quién es en una frase, su poder principal y **una hazaña concreta** del cómic
   (con su viñeta). Tarjeta `ficha_a` en la frase donde se dice su nombre o sus poderes.
3. **Personaje B (10–15 s)**: igual, `ficha_b`.
4. **El choque (20–30 s)**: si pelearon, cuenta la pelea en orden, golpe por golpe, con las viñetas
   (`impacto` en cada golpe fuerte; diálogos clave citados en voz). Si nunca pelearon, compara: «En fuerza…,
   en velocidad…, pero la clave está en…» con `comparacion`.
5. **Veredicto (5–8 s)**: quién gana y **por qué** en una frase (la razón decisiva). Tarjeta `veredicto`,
   `"impacto": true`.
6. **Cierre (2–3 s)**: pregunta al público: «¿Tú quién crees que gana? Te leo en los comentarios.»

Reglas: frases cortas, presente narrativo, nada de relleno («hoy vamos a ver…»). Datos fieles al cómic:
si algo es opinión, dilo como opinión. Las estadísticas (0–10) deben salir de lo que muestran los cómics.
Guarda el guion en `proyecto/guion.md` (tabla página → narración, como en `ejemplos/guion_ejemplo.md`)
y muéstralo antes de seguir.

### 3. Voz
- Grabada por la persona → `proyecto/voz.mp3`, leyendo exactamente el guion.
- O con ElevenLabs (`creative_generate_speech`, modelo multilingüe, español). La voz sale solo de
  `creative_list_voices` o de la persona (en este usuario existe una voz llamada «Cómics»: búscala por
  nombre). Tono: narrador épico, rápido, enérgico. Cuesta créditos: una sola toma, sin reintentar; espera
  con `creative_get_flow_run_status` y descarga el `content_url`. Anota flow_id/session_id/generación en
  `guion.md` para poder bajarla de nuevo sin pagar.

### 4. Viñetas
`python3 $SK/scripts/paneles.py proyecto/paginas/*.jpg` → `salida/paneles/` con cada viñeta numerada
(se usa `"panel": n`). Si la detección falla, usa `"caja_rel": [x0, y0, x1, y1]` (fracciones de página).
Mira las páginas tú mismo (Read sobre las imágenes) para elegir la mejor viñeta de cada frase: caras para
emociones, viñetas anchas para golpes, splash pages para el clímax.

### 5. Tarjetas
Crea `proyecto/versus.json` (formato completo en el encabezado de `scripts/tarjetas.py`; ejemplo en
`ejemplos/versus_ejemplo.json`): nombre, título corto, una viñeta-retrato de cada uno (`img` + `caja_rel`
+ `foco`), color (A cálido/rojo, B frío/morado/azul por defecto), estadísticas y ganador.
```
cd proyecto && python3 $SK/scripts/tarjetas.py versus.json
```
Revisa las 5 imágenes (`tarjetas/*.png`): caras completas, nada tapado por el texto. Ajusta `caja_rel`/`foco`.

### 6. Plan de tomas
`proyecto/plan.json` (ejemplo completo en `ejemplos/plan_ejemplo.json`). Las tarjetas se usan como una
página más: `{"texto": "...", "img": "tarjetas/vs.png", "mov": "zoom_in", "impacto": true}`. En las
tarjetas usa `zoom_in`, `zoom_out` o `quieto` (no paneos: el texto se saldría). Movimientos para viñetas:
`auto`, `zoom_in`, `zoom_out`, `pan_der`, `pan_izq`, `pan_abajo`, `pan_arriba`, `quieto`. Frases largas →
`"vinetas": [...]` con 2–3 viñetas. Añade `"encuadre": "completo"` si hay muchas viñetas muy anchas
(se ven enteras sobre fondo desenfocado). `MIN_ANCHO=0.3` si las páginas son grandes y quieres acercar más.
Música opcional: `"musica": "musica.mp3", "vol_musica": 0.15` (épica, sin letra, con licencia de uso;
baja sola cuando habla la voz).

### 7. Revisar y renderizar
```
cd proyecto
python3 $SK/scripts/motor_comic.py plan.json --fotos   # hoja con una foto por toma + tiempos
python3 $SK/scripts/motor_comic.py plan.json           # MP4 final, voz a -14 LUFS
```
Los tiempos salen solos (Whisper alinea cada frase con la voz). Mira la hoja: que cada foto
corresponda a su frase y que ninguna toma dure menos de 0.8 s. Comprueba el MP4 con `ffprobe`
(1080x1920, con audio, duración ≈ voz). Si es más de 100 MB, súbelo como Release o en partes.

### 8. Publicación
Entrega en `proyecto/publicacion.md`:
- **Título** (≤ 70 caracteres), formato: `¿Quién ganaría X o Y? | Franquicia #franquicia #comics #shorts`.
  Da 3 opciones (una pregunta directa, una polémica, una con dato: «X vs Y: el golpe que lo cambió todo»).
- **Descripción** de 2–3 líneas con los cómics usados (título y número) y la pregunta para comentar.
- **Etiquetas** (10–15): nombres de los personajes, franquicia, «quién ganaría», «versus», «cómics».
- **Miniatura/portada**: la tarjeta `vs.png` ya sirve como portada del short.

## Reglas de estilo
- Vertical siempre; nunca bandas negras: la imagen llena la pantalla.
- Primera imagen = tarjeta VS o la viñeta más brutal de la pelea. El gancho se entiende sin sonido.
- Un corte cada 1.5–3 s. Golpes, revelaciones y veredicto con `"impacto": true`.
- Sin subtítulos encima (los globos del cómic ya tienen texto). Si la persona los pide, hacer versión aparte.
- No pongas el nombre de otros canales ni copies sus guiones: el guion siempre es original.
- Los cómics tienen derechos de autor; avisa una vez que publicar es responsabilidad de quien sube el video
  y que la narración original y el análisis ayudan a que sea un uso transformador.
