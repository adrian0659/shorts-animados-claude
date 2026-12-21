# Ejemplo: La entrega del Mayo Zambada (51 s)

- `guion.txt`: el guion con fuentes y marcas de escena.
- `plan.json`: 13 escenas (11 imágenes y 2 mapas). Los tiempos se llenan con `sincronizar.py`.
- `prompts_imagenes.md`: la indicación (prompt) de cada imagen.
- `voz_original.mp3` + `palabras_elevenlabs.json`: la toma de ElevenLabs (voz «Damián», eleven_multilingual_v2) sin ajustar.
- `img/`: **imágenes de prueba** (degradados) para probar el armado. Reemplázalas con las tuyas en 9:16.
- `vista_previa.mp4`: el resultado con las imágenes de prueba, a 540 px para que pese poco.

Para reconstruirlo (desde `narco/`):
```
cd plantilla && npm install && cd ..
cp -r ejemplo/img ejemplo/plan.json plantilla/public/
python3 herramientas/ritmo.py ejemplo/voz_original.mp3 ejemplo/palabras_elevenlabs.json plantilla/public --velocidad 1.2 --pausa 0.25
python3 herramientas/sincronizar.py plantilla/public/plan.json plantilla/public/palabras.json
python3 herramientas/musica.py plantilla/public --duracion 51.3 --golpes 24.51,34.2,46.87
cd plantilla && npx remotion render src/index.ts Narco out/video.mp4 --codec h264 --crf 18
bash ../herramientas/final.sh out/video.mp4 out/FINAL.mp4
```
