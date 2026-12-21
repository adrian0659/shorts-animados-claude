# Historias del narco (formato «expediente»)

Quinto estilo del paquete: shorts verticales de 45–60 s sobre capos, fugas, capturas y extradiciones con
**fotos reales**, voz grave de documental, subtítulos en mayúsculas, franja con alias o fecha, tarjetas negras
con cifras en rojo y una ficha final de detenido. Medido en un short de referencia («¿Quién es el Z-40?»).
Todo en Python + ffmpeg; un short de 60 s se renderiza en 2–4 minutos.

La skill completa (reglas de contenido, fórmula del guion, proceso y arreglos) está en [`SKILL.md`](SKILL.md).

## Instalar
```
pip install pillow numpy faster-whisper
```
Además `ffmpeg`. Las fuentes (DejaVu, licencia libre) ya vienen en `fuentes/`.

## Pasos rápidos
1. Carpeta del proyecto: `proyectos/<nombre>/` con `fotos/`, `clips/` y `FUENTES.md` (cada dato con su fuente).
2. Guion de ~150 palabras con la fórmula de `SKILL.md`, escrito como `plan.json` (ejemplo: `ejemplos/plan_chapo.json`).
3. Voz: `python3 narco/voz_elevenlabs.py proyectos/<nombre>/plan.json VOICE_ID` (clave en `ELEVENLABS_API_KEY`) o grabada.
4. Revisar: `python3 narco/motor_narco.py proyectos/<nombre>/plan.json --fotos` → hoja con una foto por toma.
5. Render: `python3 narco/motor_narco.py proyectos/<nombre>/plan.json` → MP4 1080x1920, 30 fps, -14 LUFS.

## Tipos de toma
| Tipo | Para qué |
|---|---|
| foto (por defecto) | Foto a todo lo ancho sobre fondo desenfocado, zoom lento. `etiqueta`, `foco`, `mov`, `bn`, `impacto`, `alto`, `llenar` |
| `"video"` | Clip real (captura, operativo). `desde` en segundos |
| `"tipo": "titulo"` | Tarjeta negra: LUGAR / ESTADO · AÑO / dato en rojo |
| `"tipo": "ficha"` | Cierre: retrato pequeño sobre negro con leyenda de expediente y fundido |
| `"tipo": "negro"` | Pantalla negra solo con subtítulo |

## Cuidado
Solo hechos verificados con fuente, estatus legal exacto (presunto / acusado / sentenciado), nada de apología,
nunca imágenes de víctimas ni fotos inventadas con IA de personas reales. Las fotos de prensa tienen derechos:
publicarlas es responsabilidad de quien sube el video.
