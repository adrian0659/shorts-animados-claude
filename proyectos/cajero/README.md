# Cajero: ¿cómo sabe cuánto dinero te entrega? (2.5D cartoon)

Short 9:16 hecho con el pipeline de https://github.com/hans1801/viral-claude-shorts (estilo `2.5d_cartoon`).

Para volver a renderizarlo: copia esta carpeta a `viral-claude-shorts/videos/cajero/` y ejecuta
`node core/render.ts videos/cajero` (o `node core/preview.ts videos/cajero` para verlo en vivo).

- `plan.md`: el mundo (personaje original Leo, cajero, banco, interior de la máquina, cámara, sonido)
- `world-cartoon.ts`: el mundo y el raíl de cámara; `visuals-cartoon.ts`: las escenas
- `scenes.json`: las 12 escenas sincronizadas con la voz (`words.json`)
- `storyboard.png`: una viñeta por escena (pide cambios por número de viñeta)
