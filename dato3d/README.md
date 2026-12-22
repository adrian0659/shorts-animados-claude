# Estilo «dato curioso 3D» (three.js, todo con código)

Cuarto estilo del paquete: shorts verticales de **un dato curioso explicado en ~30 segundos**, con personajes y
objetos 3D de caricatura (formas redondas, materiales suaves tipo plastilina, luz cálida), **vistas en corte** para
enseñar lo que no se ve y **subtítulos palabra por palabra**. Todo se dibuja con código: three.js en un Chromium sin
ventana, cuadro por cuadro, sincronizado con la voz. No usa IA de video.

Ejemplo completo: [video de la manzana y los plátanos](../ejemplos/video-dato-manzana.mp4) ·
[hoja de fotos](../ejemplos/dato-manzana-hoja.jpg) · código en `ejemplos/manzana/`.
Tercer ejemplo (campo): [el cempasúchil que pelea](../ejemplos/video-dato-cempasuchil.mp4) · [hoja](../ejemplos/dato-cempasuchil-hoja.jpg) · código en `ejemplos/cempasuchil/`.
Segundo ejemplo: [el huevo que flota](../ejemplos/video-dato-huevo.mp4) · [hoja](../ejemplos/dato-huevo-hoja.jpg) · código en `ejemplos/huevo/`.

## El formato (medido de un reel viral de datos de 28 s)
- **Duración:** 25–35 s. **Voz** de un solo narrador, cálida, a ~3 palabras por segundo, sin música encima.
- **Gancho en la primera frase, sin saludo:** «Si haces X, pasa Y». El dato sorprendente va primero.
- **Una idea por frase y una toma por frase** (2–4 s cada toma). Se ve exactamente lo que se dice.
- **Vista en corte**: debajo de la tierra, dentro de una bolsa, dentro de una fruta… con partículas o brillos que
  hacen visible lo invisible (gas, nutrientes, agua, azúcar). Es la toma que más se recuerda.
- **Subtítulos palabra por palabra** en el tercio de arriba: frases de máx. 3 palabras, blancas, con contorno
  suave; las palabras clave en negrita gruesa; la palabra que se dice hace un pequeño «pop».
- **Cierre:** frase redonda que resume («Tres plantas ayudándose en un solo terreno») y luego «Sígueme para más
  datos así» con el personaje saludando.
- **Mundo:** pocos lugares (2–3), cálidos y soleados, un personaje amable y animales u objetos que reaccionan.
- **Cámara:** acercamientos lentos en cada toma, cortes con un pequeño «golpe de zoom» al entrar, y un destello
  blanco cuando cambia el lugar.

**Originalidad:** estudia el formato, nunca copies el video. Personajes, lugares, guion y voz siempre son tuyos.
No uses el nombre de la cuenta de referencia ni sus personajes.

## Instalar (una vez)
Necesitas Node 18 o más nuevo, Python 3 con numpy y ffmpeg.
```
cd dato3d
npm install                  # three, playwright y la fuente Montserrat
npx playwright install chromium
pip install numpy
```

## Hacer un video nuevo
1. **Dato y guion.** Busca un dato real y compruébalo con al menos una fuente seria. Guion de 80–95 palabras:
   gancho «Si…» → 3–4 pasos del «cómo funciona» → frase de remate → «Sígueme para más datos así».
   No exageres cifras: si no estás seguro, dilo más suave («mucho más rápido»).
2. **Voz con tiempos por palabra.** Genera `voz.mp3` (ElevenLabs da los tiempos por palabra; cualquier
   transcriptor con marcas por palabra sirve, por ejemplo Whisper) y guárdalos en `palabras.json`:
   `[{"text": "Si", "start": 0.0, "end": 0.16}, ...]`. Todo se sincroniza con ese archivo.
3. **Copia el ejemplo:** `cp -r ejemplos/manzana ejemplos/mi-dato` y cambia `voz.mp3`, `palabras.json`,
   `guion.txt` y `video.js`.
4. **Plan de tomas.** Escribe en una tabla qué se ve en cada frase (como `ejemplos/manzana`): lugar, plano
   (medio, inserto, primer plano), acción del personaje y efecto de sonido. Una toma por frase.
5. **Arma `video.js`** (ver «Cómo se escribe video.js»).
6. **Revisa con fotos** antes de renderizar todo:
   `bash motor/hoja.sh ejemplos/mi-dato 0.8,3,6,9,12,15,18,21,24,27` → `salida/hoja.jpg` (tarda segundos).
   Mira que nada tape la cara, que los objetos se vean completos, que el gas o los brillos no quemen la imagen y
   que el subtítulo no tape lo importante.
7. **Render:** `node motor/render.mjs ejemplos/mi-dato` → `salida/imagen.mp4` (1080x1920, 30 fps, sin audio).
   Unos 0.5 s por cuadro en una computadora normal (≈8 min para 30 s). Para probar más rápido:
   `--escala 0.6667` (720x1280). También puedes renderizar por partes al mismo tiempo y unirlas con ffmpeg: `--desde 10 --hasta 20 --salida tramo.mp4`.
8. **Sonido y video final:** `python3 motor/sonido.py ejemplos/mi-dato` → `salida/final.mp4`.
   Efectos y música se sintetizan (libres de derechos). La música entra desde el inicio y se corta en el remate.

## Cómo se escribe `video.js`
Exporta una función que recibe el kit (`K`) y devuelve:
```js
export default async function crear(K) {
  const { THREE, tramo, suave } = K;
  // 1) escenas: K.escena({fondo, sol, solDir, hemi, ...}) → { escena, sol }
  // 2) objetos y personaje: K.muneco(), K.manzana(), K.racimo(), K.bolsaPapel(), K.frutero(), K.naranja() ...
  // 3) animación del personaje: const pista = K.pista([[t, {pose}], ...])
  // 4) tomas: lista de {a, b, esc, de:{pos, mira, fov}, a_:{pos, mira, fov}}
  return {
    fps: 30, duracion: 30,
    cuadro(t) { /* coloca todo para el segundo t */ return { escena, camara }; },
    claves: ['palabras', 'en', 'negrita'],
    destellos: [10.2, 20.6],                       // destello blanco en los cambios de lugar
    sonidos: [{ t: 2.3, tipo: 'papel', vol: .8 }], // efectos (ver motor/sonido.py)
    musica: { bpm: 104, corte: 24.7 },             // la música se corta en el remate
  };
}
```
`cuadro(t)` debe depender solo de `t` (nada de estado acumulado): así cualquier foto suelta sale igual que en el video.

### El kit (`motor/kit.js`)
- **Tiempo:** `tramo(t, a, b)` (0→1 dentro de un intervalo), `suave`, `salida`, `rebote`, `pulso`, `lerp`, `azar(semilla)`.
- **Materiales:** `mat(color)` mate suave, `brillo(color)` plástico brillante (frutas, ojos). Texturas pintadas en
  `tex`: `madera`, `azulejo`, `kraft`, `mueble`, `cielo`, `mimbre`, `mancha`, `estrella`.
- **Formas:** `esfera`, `capsula`, `caja`, `cajaRedonda`, `cilindro`. Usa `sombra(objeto)` para que proyecte sombra.
- **Personaje:** `muneco({colores})` crea un personaje de cabeza grande con ojos, cejas, nariz, bigote, boca,
  delantal y brazos articulados. Cambia los colores (`piel`, `pelo`, `camisa`, `delantal`, `pantalon`, `zapato`)
  para hacer personajes distintos.
  - Ropa: `ropa: 'delantal'` (por defecto) o `ropa: 'campo'` (paliacate y cinturón; agrega `sombrero: true`) o `ropa: 'camisa'` (cuello, botones y bolsillo; `detalle` es el color del
    cuello y los botones). Ejemplo: `muneco({ ropa: 'camisa', colores: { camisa: '#2f6fb3' } })`.
  - `pista([[t, {cambios}], ...])`: cada llave hereda la anterior y se mezcla suave hasta la siguiente; un tercer
    valor opcional da la duración de la transición. Agrega parpadeo y respiración solos.
  - Pose: `x, z, salto, giro, torsoX, torsoZ, cabezaX/Y/Z`, brazos `hIx/hIz/cI` (izquierda de la pantalla) y
    `hDx/hDz/cD/cDz` (derecha), cara `cejas` (-1 enojo, 1 sorpresa), `picara`, `ojos`, `guino`, `pupX/pupY`,
    `boca` (-1 triste, 1 sonrisa), `abre` (boca en «o»), manos `dedo` y `pulgar`.
  - `nico.mano('I' | 'D')` da la posición de una mano para que sostenga objetos.
- **Frutas y objetos:** `platano({largo})` y `racimo({n, largo})` con `.madurar(0..1)` (verde → amarillo con pecas),
  `manzana({radio})`, `naranja`, `bolsaPapel` con `.cerrar(0..1)`, `frutero`.
- **Cocina lista:** `cocina()` → `{ escena, SUP }` (altura de la barra; el personaje va en `z = -.72`).
- **Huevo y agua:** `huevo({a, b, color, desde, hasta})` (entero o media cáscara), `vasoAgua()` con `.nivel`, `salpicadura().actualizar(t, t0)`.
- **Manos con dedos:** `punoI`/`punoD` (0 abierta · .22 relajada · .5 agarrando · 1 puño), `dedo: 1` señala con el índice,
  `pulgar: 1` hace 👍 (con `hDx: .55, cD: 1.3`), `palmaI`/`palmaD` giran la muñeca. Deja aire a los lados: la mano abierta ocupa más.
- **Campo listo (serie de agricultura):** `campo()` → `{ escena, sol, hemi, CORTE, nubes }`. Suelo en `y = 0`, tierra en corte en
  `z = CORTE`; el personaje va en `z = -.5`, las plantas en `z ≈ .22` y las raíces en `z = CORTE + .012`.
- **Plantas y subsuelo:** `jitomatera().actualizar(crece, mal, t)` (`mal` la pone amarilla), `cempasuchil().actualizar(crece, t)`,
  `raices().actualizar(k)` (crecen; `.ramas[i].curva` sirve para poner cosas encima), `gusano().actualizar(t, {x, y, giro, muerto, entra})`.
- **Efectos:** `nubeGas` (bolitas de gas que viajan de un punto a otro), `anillos` (ondas de alarma),
  `destellos` (estrellitas). Para una vista en corte arma una escena aparte (ver el corte del plátano en el ejemplo).
- **Cámara:** `camara().poner(de, a_, k, {t, vaiven, sacudir})`.

## Reglas que salieron del ejemplo
- **El gas y los brillos no van con mezcla aditiva sobre fondos claros:** queman la imagen en blanco. Usa
  opacidad baja (0.35–0.5) y que se desvanezcan cuando ya no importan.
- **En vertical cabe poco a lo ancho:** a 3 m con fov 36 solo se ve ~1 m. Junta los objetos (bolsa a la izquierda,
  personaje al centro, frutero a la derecha a ±0.35 m) o mueve la cámara para seguir la acción.
- **Las manos con un objeto delante de otro se pierden:** levanta el objeto a la altura de la cara para presentarlo.
- **Los objetos que «salen» de una bolsa** deben asomarse de verdad (unos 5 cm) o no se entiende qué hay dentro.
- **Vistas en corte:** cámara lo bastante lejos para ver el borde (la cáscara, la tierra), si no parece un plato.
- **Revisa la hoja de fotos cada vez que cambies algo:** tarda segundos y ahorra renders completos.
- **Verifica el dato antes de grabar la voz:** en el del cempasúchil la fuente cambió el guion (se siembra dos meses antes,
  no basta con ponerlo al lado). Si el dato tiene límites, dilo en una frase corta.
- **Subtítulo contra la cara:** apunta la cámara un poco más arriba para que el texto caiga en la pared, encima del pelo.
- **Nada hundido en el piso:** revisa que cada objeto apoyado se vea completo; en el racimo, la corona va arriba
  y la panza de los plátanos toca el piso.
- **Parpadeo en el gancho:** usa `pista(llaves, { parpadeo: 1.7 })` para que el primero no caiga en la sorpresa.
