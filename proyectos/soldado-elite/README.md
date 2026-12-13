# Piloto: «¿Y si nacieras soldado de élite?» (9:16)

Short vertical de 60 s en el formato «la vida de un personaje edad por edad»: 2D plano, cabezas redondas,
contorno grueso, rótulos «EDAD X», etiquetas con flecha y subtítulos palabra por palabra.
Personaje **original**: Leo Navarro, alias **Cuervo**. Todo (dibujos, música y efectos) se genera con código.

## Guion para grabar tu voz

Lee con tono de documental, con calma. **Deja 1 segundo de silencio entre cada párrafo**: el script usa
esas pausas para saber dónde empieza cada edad.

1. ¿Y si nacieras para convertirte en el soldado más temido del mundo?
2. Edad cero. Leo Navarro nace en un pueblo de montaña. No llora... solo mira a todos con el ceño fruncido.
3. Edad siete. Mientras los otros niños juegan, él escala la torre de agua del pueblo. Baja con un brazo roto... y una sonrisa.
4. Edad quince. Su padre, guardabosques, le enseña a moverse sin hacer ruido. Leo aprende a desaparecer.
5. Edad dieciocho. Se enlista. En la primera prueba empiezan cien reclutas. Solo terminan tres. Él llega primero.
6. Edad veinticuatro. Lo eligen para una unidad que, oficialmente, no existe. Le dan un nuevo nombre: Cuervo.
7. Edad veintisiete. Una misión sale mal. Su equipo queda atrapado tras las líneas enemigas. Cuervo los saca a todos... cargando a uno en la espalda.
8. Edad treinta. Nadie conoce su cara. Pero cuando su nombre suena en la radio... el enemigo se retira.
9. ¿Quieres saber qué pasó en su última misión? Síguenos para la parte dos.

Consejos: graba en un cuarto sin eco (un clóset con ropa sirve), con el móvil a un palmo de la boca,
en un solo archivo. Cualquier formato vale (m4a, mp3, wav). Ideal: entre 50 y 65 segundos.

## Cómo se produce

```bash
npm install
python3 -m pip install numpy scipy soundfile
python3 scripts/sincronizar.py /ruta/a/mi_voz.m4a   # ajusta las escenas a tu voz -> src/tiempos.json
python3 scripts/audio.py                            # música + efectos + tu voz -> public/mezcla.wav
./render.sh video                                   # -> out/soldado-elite.mp4 (1080x1920, 30 fps)
```

Vista previa interactiva: `npm run studio`. Fotogramas sueltos: `node scripts/fotos.mjs 100 500 900`.

## Archivos

| Archivo | Qué es |
|---|---|
| `src/personajes.tsx` | El personaje por piezas (ojos que parpadean, cejas, boca, ropa, máscara, casco…) y Leo en cada edad |
| `src/escenas.tsx` | Las 9 escenas: gancho, edades 0, 7, 15, 18, 24, 27, 30 y final |
| `src/ui.tsx` | Rótulos «EDAD X», etiquetas con flecha, subtítulos, cámara, partículas, llamas |
| `src/guion.ts` | Las frases de cada escena (para los subtítulos) |
| `src/tiempos.json` | Inicio y fin de cada escena, en segundos |
| `scripts/audio.py` | Música original y efectos sintetizados, y mezcla con la voz |
| `scripts/sincronizar.py` | Ajusta los tiempos a tu voz grabada |

Para otro episodio: cambia el guion, los tiempos y el aspecto del personaje (`LEO` en `personajes.tsx`).
Usa siempre personajes propios: no copies personajes de videojuegos o películas.
