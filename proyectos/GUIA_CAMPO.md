# Shorts 3D de inventos para el campo: cómo se hacen

Shorts verticales para YouTube (1080x1920, 24 fps, 60-75 s) inspirados en el estilo de @ingenieria329 (TikTok), con identidad propia.
Ejemplos: `yuca/` (prueba de cianuro), `ariete/` (bomba de ariete), `biogas/` (gas con estiércol), `bicibomba/` (tutorial, el más completo: **copiar de aquí**).

## Trato con el dueño del canal
- Hablarle en español, corto, con palabras sencillas y sin términos técnicos.
- Preguntar solo lo que de verdad haga falta; terminar con la pregunta de aprobación en su propio párrafo.
- Su correo es privado. No pedir claves en el chat.

## Reglas de estilo
- Personajes 3D de caricatura (campesino, señora, niño, niña, perro, gallina) en un campo con casa, cerca y milpa. **Maíz** (`comun.CULTIVO='maiz'`), no yuca: sus hojas se parecen a la marihuana.
- Título fijo arriba en 2 renglones: blanco y verde (120,235,90), Poppins (`fuentes/`). Subtítulos blancos, letreros verdes con las medidas, círculo verde con el número de cada paso. El título cambia por sección y no debe tapar caras ni sombreros.
- **Sin música.** Solo voz y efectos hechos con código.
- Gancho viral en los primeros segundos: mostrar el resultado sorprendente antes de explicar.
- Movimiento natural de brazos y piernas: revisarlo en varios cuadros. No meter animales que no hagan falta.
- Los cortes transparentes (pozo, tubo) deben dejar ver cómo funciona.

## Proceso (con aprobación en cada punto marcado con *)
1. Dar 5 ideas y que elija una.*
2. Investigar en fuentes confiables; anotar en `guion.md` qué está comprobado y qué no. Incluir avisos de seguridad.
3. Escribir el guion (gancho, pasos, errores comunes, cierre) y mostrarlo.*
4. Voz con ElevenLabs: conector completo (el que tiene imagen y video), modelo `eleven_v4`, voz Jarnathan `c6SfcYrb2t09NHXiT80T`, `generations_count` 1. Gasta créditos: nunca repetir una generación a ciegas. Guardar en `audio/` y subir con `git add -f`.
5. Tiempos de palabras con faster-whisper `small`, pasándole el audio como arreglo de numpy (con la ruta falla). Los subtítulos salen de `guion.md`, no de whisper.
6. Prueba corta de la escena más difícil, en movimiento, y mostrarla.*
7. `tomas.py` (duraciones según la voz), `escenas.py` (todas las tomas); revisar fotos con `revisar_tomas.sh`.
8. Borrador en movimiento: `bash borr.sh "--borrador --muestras 3 --escala 28"`, luego `python3 montar.py ../fuentes --borrador`. Revisar toma por toma y mostrarlo.*
9. Render final: `bash borr.sh ""` (10 muestras, 50 %, 3 procesos; unas 4-5 h por 1700 cuadros). Se corre en segundo plano en tandas de 2 h; al relanzar sigue donde quedó.
10. `python3 montar.py ../fuentes`. Revisar: número de cuadros, 1080x1920, volumen cerca de -15 LUFS, sin cuadros negros ni congelados, y que la transcripción coincida con el guion.
11. Entregar con título para YouTube, descripción (con avisos de seguridad y fuentes) y hashtags.

## Técnica
- Blender como módulo de Python: `pip install bpy==5.3.1 faster-whisper pillow numpy scipy`, y ffmpeg. Cycles en CPU, todo hecho con código.
- Piezas compartidas: `campo3d.py` (campo), `personajes3d.py` (personajes), `biogas/comun.py` (escena, cámara, gestos). Si se cambian, no romper los videos anteriores.
- `borr.sh` tiene escrita la carpeta temporal y la lista de tomas: ajustarlas en cada proyecto.
- Los `salida/` no se suben a git. Guardar el código seguido: el equipo es temporal.
