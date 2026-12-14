# «¿Y si nacieras como Leónidas?» (9:16)

Short vertical (~85 s) en el formato «la vida de un personaje edad por edad», sobre Leónidas I,
rey de Esparta (c. 540–480 a. C.). Personaje histórico: sin derechos de autor. El diseño es propio
(no copia la película *300*). Fuentes: Heródoto, *Historias* VII; Plutarco, *Vida de Licurgo* y *Dichos de espartanos*.
Las edades son aproximadas: no se conoce el año exacto de su nacimiento.

## Guion para grabar tu voz

Tono de documental, con calma. **Deja 1 segundo de silencio entre cada párrafo** (son 10).

1. ¿Y si nacieras en la ciudad más dura de la historia... y te convirtieras en su rey más legendario?
2. Edad cero. Esparta, hace dos mil quinientos años. Nada más nacer, los ancianos lo examinan. Si un bebé parecía débil, lo abandonaban en el monte.
3. Edad siete. Leónidas es el tercer hijo del rey: nadie espera que gobierne. Así que va a la agogé, como cualquier niño espartano. Descalzo, con hambre... y obligado a robar su comida sin que lo atrapen.
4. Edad veinte. Ya es soldado. Y en Esparta, las madres despedían a sus hijos con una frase: vuelve con tu escudo... o sobre él.
5. Edad cincuenta. Sus dos hermanos mayores mueren. Y el niño que nadie esperaba se convierte en rey de Esparta.
6. Edad sesenta. El rey persa Jerjes invade Grecia con un ejército gigantesco. El oráculo advierte: o cae Esparta... o muere uno de sus reyes. Leónidas elige a trescientos hombres.
7. En el paso de las Termópilas, Jerjes le exige entregar las armas. Leónidas responde: ven a tomarlas.
8. Resisten tres días. Hasta que un traidor guía a los persas por un sendero de la montaña. Leónidas despide a casi todos los aliados... y se queda.
9. Muere en el paso. Pero su sacrificio se vuelve leyenda... y en menos de un año, Grecia derrota a los persas.
10. ¿Quieres saber qué le pasó al traidor que lo vendió? Síguenos para la parte dos.

Pronunciación: «agogé» = a-go-GUÉ; «Termópilas» = ter-MÓ-pi-las.

## Producción

```bash
npm install                                          # (o usa node_modules del proyecto soldado-elite)
python3 scripts/sincronizar.py /ruta/a/mi_voz.m4a    # ajusta las 10 escenas a tu voz
python3 scripts/audio.py                             # música + efectos + voz -> public/mezcla.wav
./render.sh video                                    # -> out/leonidas.mp4 (1080x1920, 30 fps)
```

Misma estructura que `proyectos/soldado-elite`: `src/personajes.tsx` (ahora con casco corintio, capa roja,
coraza, tiara persa, velo y pelo largo), `src/escenas.tsx` (las 10 escenas), `src/guion.ts`, `src/tiempos.json`.
