---
name: historias-narco
description: >-
  Crea shorts verticales documentales sobre narcotráfico al estilo noticiero (como «Historias del narco»):
  voz dramática, imágenes cinematográficas con zoom lento marcadas «IMAGEN ILUSTRATIVA», títulos con barra
  dorada y letra de máquina de escribir, citas en caja blanca con texto amarillo, fotos tipo polaroid, cifras
  que cuentan y mapas oscuros animados con rutas. Úsala cuando pidan «un video de narcos», «un short del
  Mayo / del Chapo / de un cártel», «la historia de la captura de…», «un video como el de Historias del narco»
  o cualquier crónica real de crimen organizado en formato vertical. Todo en español.
---

# Historias del narco: shorts documentales verticales

Hace shorts de 30 a 90 s, en 1080x1920 y a 30 fps, que cuentan un hecho **real y documentado** del narcotráfico con el
lenguaje visual de un noticiero de investigación. El video se arma con código (Remotion), así que cada rótulo,
mapa y movimiento de cámara es exacto y se puede repetir. Tú pones el tema, y la skill hace la investigación, el
guion, la voz, las imágenes, el plan de escenas, la música, el render y los textos para publicar.

Ejemplo completo y probado: `ejemplo/`, «La entrega del Mayo Zambada» (51 s, 13 escenas, 2 mapas).
Guía visual con medidas y colores: `referencias/ESTILO.md`.

## Reglas que no se rompen (contenido)
Este género tiene riesgos legales y de plataforma. Respétalos siempre, aunque la persona pida lo contrario:
1. **Solo hechos verificables.** Cada dato lleva su fuente (DOJ, FGR, sentencia, AP, Reuters, Ríodoce, Zeta,
   Proceso, InSight Crime…). Escríbelas arriba del `guion.txt`. Si algo no está confirmado, dilo así: «según su
   carta», «de acuerdo con la Fiscalía», «presuntamente». A quien no tiene sentencia nunca lo llames culpable.
2. **Sin apología.** No se presenta al narco como héroe ni como modelo a seguir. Nada de «el patrón», de
   música que lo glorifique, de lujo presumido como meta ni de llamados a unirse. Se cuenta como una crónica:
   qué pasó, cómo cayó y lo que costó.
3. **Las imágenes de IA siempre llevan «IMAGEN ILUSTRATIVA»** (la plantilla lo pone sola; no lo quites). Con IA
   **no se fabrica la cara reconocible de una persona real** ni una escena que pueda pasar por foto auténtica
   del hecho: usa siluetas, tomas de espaldas, manos, objetos, lugares o rostros desenfocados. Para la cara real usa
   el rótulo `polaroid` con una foto pública y con permiso (ficha de recompensa del gobierno de EE.UU., boletín
   oficial de la FGR o de la Marina, foto de agencia con licencia) y da el crédito en la descripción.
4. **Nada de gore** ni de cuerpos, víctimas identificables, menores o datos personales de familias.
5. Si la persona pide inventar un hecho, ponerlo como noticia real o burlarse de las víctimas, explícale por qué no
   y ofrécele la versión documental.

## Antes de empezar
- Habla en español sencillo. Si la persona es principiante, pregunta una cosa a la vez.
- Revisa que haya Node 18 o más nuevo, ffmpeg y Python 3 con numpy. Instala la plantilla con `npm install` dentro de una copia
  de `plantilla/`.
- **Voz:** de ElevenLabs con la herramienta `creative_generate_speech` si el conector está disponible (el resultado
  trae los tiempos de cada palabra), o con `herramientas/voz.py` y la variable `ELEVENLABS_API_KEY`, o grabada por la
  persona (y luego `voz.py transcribir`). Avisa que ElevenLabs gasta créditos. Nunca pidas claves en el chat.
- **Imágenes:** con el generador que prefiera la persona (ElevenLabs `creative_generate_image`, Google Flow / Imagen,
  Midjourney, etc.). Antes de generar varias, calcula el costo con `estimate_only` y pide su permiso.
- Si Remotion no puede bajar su navegador (red cerrada), usa `--browser-executable` con un Chrome o Chromium que ya
  esté instalado.

## Proceso

### 1. Tema e investigación
Pide el tema, o propón 5: capturas, fugas, traiciones, operativos, juicios o rutas. Investiga con fuentes
confiables y escribe en 6 a 10 viñetas los hechos con fecha, lugar, cifra y fuente. Busca **el detalle raro o humano** que
da el gancho («llegó la Marina y no lo podían despertar», «se entregó en un avión que no sabía a dónde iba»).

### 2. Guion (45–60 s ≈ 130–170 palabras)
Fórmula del estilo (ver `ejemplo/guion.txt`):
- **Gancho (0–3 s):** la frase más fuerte, sin introducción. Nada de «hoy te voy a contar».
- **Marca de tiempo:** día, hora y lugar, como crónica («Martes 11, en la mañana. Helicópteros sobre El Salto.»).
- **Escalada:** 3 o 4 golpes cortos y cada uno sube la tensión. Frases de 6 a 14 palabras.
- **Quién es quién:** apodo, nombre real, edad y cargo, en una línea cada uno.
- **La cita:** lo que alguien dijo, atribuido («Según su carta…»).
- **Consecuencia** y **remate seco** en la última palabra. Puede cerrar con una pregunta que invite a comentar.
Divide el guion en escenas `[01] …` de **2 a 5 s** cada una (de 6 a 15 palabras). Cada escena es una imagen o un mapa.
Muestra el guion y espera a que lo apruebe.

### 3. Voz y ritmo
- **Voz de la casa: «Narcos»** (voz clonada de la persona, acento mexicano, `voice_id` `MQLNtHTzHgb7hGyKKuI0`). Úsala por
  defecto; solo cambia si la persona pide otra. Ya habla a unas 3 palabras por segundo: en `ritmo.py` usa `--velocidad 1.0`
  (solo recorta pausas) y en `tiempos_por_pausas.py` usa `--umbral -30 --pausa 0.12`, porque hace pausas cortas.
- Si no hay voz de la casa, elige una voz grave de narrador documental en español latino (con ElevenLabs, `creative_list_voices` con
  `languages: ["es"]` y la búsqueda «deep documentary narrator»). El ejemplo usa «Damián» con `eleven_multilingual_v2`.
- Genera **una** toma con todo el guion. Guarda el mp3 y la lista `words` (inicio y fin de cada palabra).
- Si la toma llega **sin** `words`, calcula los tiempos con las pausas del audio (sin gastar créditos):
  `python herramientas/tiempos_por_pausas.py voz_original.mp3 guion.txt palabras_estimadas.json`
  La tabla que imprime debe mostrar cada frase en su tramo. Si no, ajusta `--umbral` (de -30 a -40) o `--pausa`.
- La voz sale lenta (de 2.2 a 2.5 palabras por segundo). Ajústala:
  `python herramientas/ritmo.py voz_original.mp3 palabras_elevenlabs.json public/ --velocidad 1.2 --pausa 0.25`
  Meta: de 2.8 a 3.4 palabras por segundo (los números largos como «2024» bajan el promedio) y ninguna pausa de más de 0.25 s.

### 4. Plan de escenas (`public/plan.json`)
Copia `ejemplo/plan.json` y cambia el contenido. Cada escena lleva `texto` (lo que se oye mientras está en
pantalla); los tiempos se ponen solos:
`python herramientas/sincronizar.py public/plan.json public/palabras.json`
La tabla avisa si una escena es muy corta (menos de 1.2 s) o muy larga (más de 6 s); en ese caso, pártela.

Tipos de escena y rótulo (todos están en `plantilla/src/tipos.ts`):
| Qué | Cuándo usarlo |
|---|---|
| `imagen` + `mov` (`acercar`, `alejar`, `izquierda`, `derecha`, `subir`, `bajar`) | Casi todas las escenas. Alterna movimientos y nunca repitas dos iguales seguidos |
| `marco: "ovalo"` | Ficha policial, con viñeta blanca alrededor de la cara |
| `grado` (`frio`, `noche`, `calido`, `neutro`) | `noche` para operativos y emboscadas, `calido` para dinero y cartas, `frio` para lo oficial |
| `entrada` (`golpe`, `flash`, `fundido`) | `golpe` en revelaciones, `flash` en fechas o capturas, `fundido` para cambiar de tiempo |
| rótulo `titulo` | Nombre y apodo, o día y hora. Título en serif mayúscula con un subtítulo de 2 a 4 palabras |
| rótulo `cita` | Lo que dijo alguien: `arriba` es quién lo dijo y `abajo` son 1 a 3 palabras fuertes en amarillo |
| rótulo `cifra` | Dinero, años, toneladas o muertos. El número cuenta hacia arriba |
| rótulo `polaroid` | La foto real y pública de la persona, con su nombre |
| rótulo `dato` | Línea chica de contexto: «EL BUEN TIPO · 12 AÑOS», «SANTA TERESA · NUEVO MÉXICO» |
| rótulo `fuente` | La fuente al final o junto a un dato delicado |
| `mapa` | Cada vez que alguien se mueve o un lugar importa. `vista` y `vistaFinal` mueven la cámara; `ancho` son los grados de longitud que caben en pantalla (unos 30 para todo México, 12 para el noroeste y 4 para Culiacán) |
Ritmo de rótulos: **como máximo uno nuevo por escena**, entrando de 0.2 a 0.4 s **antes** de la palabra que nombra.
Las ciudades están en `plantilla/public/mapas/ciudades.json`; agrega las que falten como `[longitud, latitud]`.
Los nombres de los estados son los del geojson («Sinaloa», «Ciudad de México», «Estado de México»…).

### 5. Imágenes (`public/img/NN.jpg`, en vertical 9:16)
**Opción A: fotos reales de internet** (si la persona lo pide, o si prefiere no usar IA):
- Busca **solo con licencia libre**: Wikimedia Commons (API `list=search` en el espacio de nombres 6 y `prop=imageinfo&iiprop=url|extmetadata`
  para ver la licencia y el autor) y fotos oficiales del gobierno de EE. UU. (DEA, ICE, DOJ, FBI y el Ejército: dominio público).
  Nunca uses fotos de agencias (AP, Reuters, Getty, AFP) ni de periódicos: tienen derechos de autor.
- **Revisa al autor aunque diga CC0 o dominio público.** Si el autor es fotógrafo de una agencia, la licencia
  probablemente está mal puesta: descártala (pasó con la foto del túnel del Chapo, de AP).
- Commons limita las descargas: usa un User-Agent genérico, espera unos segundos entre cada archivo y, si la foto pasa de 1920 px,
  baja la miniatura `.../thumb/<ruta>/1920px-<nombre>`.
- Pon la etiqueta que corresponda con `"etiqueta"`: «Foto: DEA», «Foto: ICE» o «Imagen de archivo» (cuando la foto es real pero no del
  hecho, como un entrenamiento de la Marina). Recorta las fotos horizontales con `"foco": [x, y]`.
- Escribe `CREDITOS.md` (archivo, licencia, autor) y pon los créditos en la descripción del video.
- Lo que no tenga foto libre (operativos, persecuciones, casas) se cuenta con **mapas**, no con fotos inventadas.

**Opción B: imágenes con IA**
Escribe una indicación (prompt) por escena en `prompts_imagenes.md` con esta fórmula:
`[acción o escena concreta], [lugar y hora], [luz], fotografía documental cinematográfica, lente 35 mm, grano de
película, colores apagados, sin texto, sin logos, vertical 9:16`.
- Que haya variedad: plano general del lugar, detalle (manos, armas sin disparar, dinero, documentos), vehículos
  (helicópteros, camionetas, avionetas) y gente de espaldas.
- Respeta la regla 3: nada de caras reales hechas con IA.
- Revisa cada imagen: sin texto deformado, sin manos rotas y sin uniformes o insignias equivocados (la Marina de México
  usa pixelado azul y gris; el Ejército, verde).

### 6. Música y efectos
`python herramientas/musica.py public/ --duracion <segundos> --golpes <inicio de las escenas con golpe>`
Genera una cama de tensión original (dron grave, latido, cuerdas tensas y tic-tac), con un silencio corto y un impacto en cada
golpe, más `sonidos/golpe|whoosh|flash|tecla|sube.wav`. Ponlos en cada escena con `"sfx"`. La mezcla deja la voz al frente:
`volMusica` entre 0.15 y 0.25.

### 7. Revisar y renderizar
- Fotos sueltas: `npx remotion still src/index.ts Narco out/f.png --frame=300 --scale=0.5`. Revisa sobre todo que el texto
  no se encime, que no tape caras y que todo quede dentro de la zona segura (los textos entre y = 200 y 1500;
  abajo y a la derecha están los botones de la app).
- Video: `npx remotion render src/index.ts Narco out/video.mp4 --codec h264 --crf 18`
- Volumen final: `bash herramientas/final.sh out/video.mp4 out/FINAL.mp4` (a -14 LUFS).
- Comprueba con ffprobe que el video tenga imagen y audio y que dure lo mismo que la voz. No lo des por terminado sin verlo.

### 8. Publicar
Entrega 3 títulos (con gancho y sin clickbait falso; el estilo es «La captura del X: llegó la Marina y…»),
una descripción con las **fuentes y los créditos de las fotos**, la etiqueta «Imágenes ilustrativas generadas con IA» y
entre 8 y 12 etiquetas. En YouTube marca el contenido alterado o sintético cuando corresponda.

## Lo que aprendimos con «La última captura del Chapo» (`proyectos/chapo-2016/`)
- La toma de 72 s de ElevenLabs llegó sin tiempos por palabra: `tiempos_por_pausas.py` acertó las 25 frases.
- Con `ritmo.py` a 1.2 quedó en 57 s y a 3.0 palabras por segundo.
- De 18 fotos libres se usaron 10. Las escenas sin foto (la fuga, la huida por carretera) quedaron mejor como mapa.
- Una escena de 6.7 s con una cita se partió en dos: primero quién habla (con su foto) y luego la cita sobre otra imagen.

## Lo que aprendimos con el ejemplo
- La voz de ElevenLabs sale a unas 2.3 palabras por segundo, demasiado lenta para un short. `ritmo.py` a 1.2 la deja a unas 2.9
  sin que suene acelerada.
- Si una escena pasa de 6 s, se siente lenta: pártela en dos imágenes.
- Dos mapas por video bastan: el primero para ubicar y el segundo para la consecuencia.
- Un rótulo `cita` con `posicion: "abajo"` queda justo arriba de «IMAGEN ILUSTRATIVA»; si la escena trae `dato`, súbelo con `y`.
