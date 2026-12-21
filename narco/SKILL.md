---
name: historias-del-narco
description: >-
  Crea shorts verticales de historias del narco en formato «expediente»: fotos reales de prensa con zoom
  lento sobre fondo desenfocado, voz grave de documental, subtítulos en mayúsculas, franja con alias o
  fecha, tarjetas negras con cifras en rojo y ficha final de detenido. Úsala cuando pidan un video como
  «¿Quién es el Z-40?», historias de capos, cárteles, fugas, capturas o extradiciones para TikTok,
  Reels o Shorts, o «hazme otro video de narcos como este». Todo en español, con Python + ffmpeg.
---

# Historias del narco (formato expediente)

Short de 45–60 s que cuenta la vida de un capo, una fuga o una captura **con hechos verificados**, como un
expediente que se abre: foto icónica → identidad y alias → ascenso → terror en la región → tarjetas con
los hechos clave → caída con fecha exacta → extradición o sentencia → cierre que regresa al lugar del inicio.

El formato se midió en un short de referencia («¿Quién es el Z-40?», 60 s). Sirve para estudiar el estilo:
**nunca copies su guion ni sus tomas**; cada historia, guion y voz son nuevos.

Motor: `motor_narco.py` (Python + Pillow + numpy + ffmpeg; Whisper para sincronizar). Un short de 60 s se
renderiza en 2–4 minutos en una computadora normal.

## Cómo acompañar a la persona
- Habla en español sencillo, una pregunta a la vez si es principiante. No pidas claves en el chat.
- Si no dio tema, propón **5 historias** (capo, año, el gancho en una frase) y deja que elija.
- Guarda todo en una carpeta de proyecto (p. ej. `proyectos/<nombre>/`) con `fotos/`, `clips/`, `voz.mp3`,
  `plan.json`, `FUENTES.md` y `salida/`.
- Antes de generar la voz, muestra el guion y espera su visto bueno. Después hazlo de corrido.
- Muestra la hoja de revisión (`--fotos`) antes del render final. Verifica que el MP4 tenga imagen y audio.

## Reglas de contenido (no negociables)
1. **Solo hechos verificables**, cada uno con su fuente en `FUENTES.md` (comunicados de FGR, SEMAR, SEDENA,
   Departamento de Justicia de EE. UU., DEA, y prensa seria: Proceso, Animal Político, El Universal, Milenio,
   Reuters, AP, BBC Mundo, InSight Crime). Si las fuentes no coinciden en una cifra, usa la más conservadora o
   dila como «más de…». No inventes diálogos ni escenas.
2. **Estatus legal exacto**: «detenido», «acusado de», «presunto», «sentenciado». Quien no tiene sentencia es
   *probable responsable* o *acusado*, nunca «culpable». Revisa si hubo cambios recientes (extradición,
   sentencia, muerte) antes de escribir el «Hoy…».
3. **Nada de apología**: tono de documental, no de admiración. Sin narcocorridos, sin presumir lujos ni armas
   como trofeo, sin frases tipo «leyenda» o «el más chingón». La historia siempre muestra la consecuencia
   (captura, cárcel, víctimas).
4. **Respeto a las víctimas**: nunca cadáveres, sangre, cuerpos ni rostros de víctimas o menores. Las masacres
   se cuentan con una tarjeta negra (lugar · año · cifra), no con fotos.
5. **Solo figuras públicas** con antecedentes publicados. Nada sobre particulares, familiares sin cargos, ni
   rumores de redes.
6. **Nunca fotos inventadas con IA** de personas reales presentadas como reales. Si falta una imagen, usa una
   tarjeta negra o un lugar/objeto genérico.
7. **Imágenes**: prioriza las oficiales (las fotos de comunicados de gobierno y las de agencias federales de
   EE. UU. suelen poder reutilizarse) y Wikimedia Commons. Las de prensa tienen derechos: avisa que publicarlas
   es responsabilidad de quien sube el video. Anota el origen de cada foto en `FUENTES.md`.

## Fórmula del guion (60 s ≈ 150 palabras, 2.4–2.7 palabras por segundo)
| Tiempo | Bloque | Qué se dice | Qué se ve |
|---|---|---|---|
| 0–6 s | **Gancho** | El misterio o el instante absurdo en una frase: «Durante años, esta fue una de las pocas imágenes…», «El 11 de julio de 2015, un hombre entró a la regadera… y desapareció.» | La foto más icónica, zoom lento |
| 6–12 s | **Identidad** | Nombre completo, de dónde es, y el alias con pausa: «Su clave… Z-40.» | Ficha o retrato con la **etiqueta** del alias e `impacto` |
| 12–21 s | **Ascenso** | De dónde salió y cómo subió, una cifra de poder | Foto de decomiso, operativo o grupo |
| 21–30 s | **Escala del terror** | Lo que vivió la región, frases de 3–4 palabras; remate de tensión: «…pero él seguía libre.» | 2–3 fotos de un segundo y medio a tres |
| 30–39 s | **Hechos clave** | Masacre, cambio de mando, primera fuga | **Tarjetas negras**: LUGAR / ESTADO · AÑO / cifra en rojo |
| 39–50 s | **La caída** | Fecha exacta y cómo cayó, con un contraste irónico: «sin disparar una sola bala», «el hombre que gobernó con el miedo caminaba esposado» | Clip o foto de la captura con **etiqueta de fecha** |
| 50–54 s | **Después** | Extradición o sentencia con mes y año | Foto en blanco y negro con etiqueta de fecha |
| 54–60 s | **Cierre** | «Hoy…» + estatus + regreso al lugar del gancho: «…lejos de Tamaulipas.» | **Ficha** pequeña sobre negro, leyenda tipo expediente, fundido |

Estilo de escritura:
- Frases cortas. Pausas con «…» antes del dato fuerte (el alias, la fecha, el giro).
- Presente dramático en los momentos clave: «En 2012 cae Lazcano», «La Marina lo detiene».
- Fechas completas en la caída («el 15 de julio de 2013»); cifras exactas («72 migrantes»).
- Nunca describas lo que ya se ve. El video termina en la última palabra + 1 s de fundido.
- Título del video como pregunta: «¿Quién es el Z-40?», «¿Cómo escapó el Chapo?».

## Proceso
1. **Instalar**: `pip install pillow numpy faster-whisper` y `ffmpeg`. Las fuentes ya vienen en `fuentes/`.
2. **Investigar** y escribir `FUENTES.md` (hecho → fuente con enlace y fecha).
3. **Guion** con la fórmula de arriba, partido en tomas: **una frase = una toma**, un corte cada 2–6 s
   (promedio ~5 s; las enumeraciones rápidas, de 1.5–3 s). Escríbelo directamente en `plan.json`
   (formato en el encabezado de `motor_narco.py`; ejemplo completo en `ejemplos/plan_chapo.json`).
4. **Fotos y clips** en `fotos/` y `clips/`, nombrados por orden (`01_...jpg`). Lo más grandes posible.
   Fotos verticales o retratos: usa `"foco": [x, y]` para que el zoom vaya a la cara. Clips: `"desde"` en
   segundos.
5. **Voz** (elige una):
   - ElevenLabs: con el conector de ElevenLabs (`creative_list_voices` → voz masculina grave en español
     latino, tono de documental → `creative_generate_speech`) o con
     `python3 voz_elevenlabs.py plan.json VOICE_ID` (lee la clave de `ELEVENLABS_API_KEY`). Modelo
     multilingüe, estabilidad ~0.55, velocidad ~0.92. Avisa que gasta créditos.
   - Grabada por la persona: voz grave, pausada, leyendo **exactamente** el texto del plan.
   La voz debe decir el mismo texto que el plan: el motor corta cada toma y pone cada subtítulo cuando la
   voz dice esa palabra (si Whisper oye mal un nombre, el motor lo corrige con el guion).
6. **Revisar**: `python3 motor_narco.py proyectos/<nombre>/plan.json --fotos` → `salida/<nombre>_hoja.jpg`
   con una foto por toma y su tiempo. Revisa que ninguna cara quede cortada y que los subtítulos no tapen
   lo importante (ajusta `foco`, `mov`, `alto`).
7. **Render**: `python3 motor_narco.py proyectos/<nombre>/plan.json` → MP4 1080x1920, 30 fps, voz a -14 LUFS
   con música oscura sintetizada que baja sola cuando se habla, golpes graves en las tomas con `impacto`.
   Comprueba duración, imagen y audio (`ffprobe`) y mira 3–4 cuadros sueltos antes de entregar.
8. **Publicación**: entrega título (pregunta), descripción de 2 líneas con las fuentes principales y
   hashtags (`#narcos #historia #mexico #documental #truecrime` + el alias). Recomienda marcar el video como
   contenido informativo/documental.

## Look medido (ya está en el motor; no lo cambies sin razón)
- Foto a todo lo ancho ocupando 58–74 % del alto, centrada, sobre la misma foto desenfocada al 42 % de brillo.
- Zoom lento ~9 % por toma (Ken Burns), viñeta fuerte, grano fino, color algo desaturado y frío.
- Franja superior negra translúcida del 7.8 % al 15 % del alto con la etiqueta en blanco, negrita.
- Subtítulos en MAYÚSCULAS, blanco con contorno negro, 1–2 renglones de ≤19 letras, centrados al 80 % del alto,
  aparecen en 0.12 s. Cortan en cada coma o punto y nunca terminan en «de», «la», «a»...
- Tarjeta negra: título grande al 42 %, segunda línea al 50 %, dato en rojo al 58 % que aparece después.
- Ficha final: retrato vertical al 50 % del ancho sobre negro, leyenda en letra de máquina espaciada, fundido.
- Mezcla: música ~14 dB bajo la voz, loudness final -14 LUFS.

## Arreglos conocidos
- **El subtítulo sale antes o después de tiempo**: el texto del plan no coincide con lo que dice la voz.
  Corrígelo y borra `voz.palabras.json` para que Whisper vuelva a escuchar.
- **La foto ancha corta a la gente de los lados**: usa `"foco": [x, 0.5]` hacia quien importa o
  `"alto": 0.45` para verla más completa; `"mov": "pan_der"` la recorre.
- **Foto pequeña o borrosa**: busca una versión más grande; nunca la escales más del doble.
- **Clip con subtítulos o logos quemados**: recórtalo antes con ffmpeg (`crop`) o usa otro momento (`desde`).
- **Video muy largo**: recorta el guion, no aceleres la voz por encima de 1.0.
