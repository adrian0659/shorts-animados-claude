# La niñera (parte 1)

Vertical 9:16, unos 100 s, 10 clips de 10 s. Español mexicano, sin narrador.
Regla del mundo: todos son velas. **Cuando alguien miente, se le escurre la cera.** La flama muestra la emoción.

| Personaje | Cera y flama | Hoja de referencia (job de Higgsfield) |
|---|---|---|
| Damián, 36, el esposo | azul marino, flama ámbar | 29842a66-b055-4573-a37c-614f128d3716 |
| Renata, 33, la esposa | marfil, flama violeta | c7314304-3239-4f58-a4ba-604370d0a959 |
| Luz, 32, la niñera | coral, flama dorada, llavecita al cuello | 62087353-493b-4485-8633-d2e73edc83a1 |

| # | Lugar | Acción y diálogo |
|---|---|---|
| 1 | Recámara, 3 a. m. | Renata despierta sola. Se enciende el monitor del bebé. **Damián (monitor):** «Apúrate, antes de que despierte mi esposa.» **Renata:** «¿Con quién habla mi marido a las tres de la mañana?» |
| 2 | Cuarto del bebé | Renata prende la luz. Damián y Luz brincan junto a la cuna. **Damián:** «¡Mi amor! El bebé estaba llorando.» **Renata:** «Qué raro. El bebé está con mi mamá.» |
| 3 | Cuarto del bebé | La cuna está vacía. **Luz:** «Yo nomás vine por mi suéter, señora.» A Damián le escurre la cera. **Renata:** «Te estás derritiendo, Damián.» |
| 4 | Cocina, mañana | Damián con maleta. **Damián:** «Me voy a Monterrey. Junta de trabajo.» **Renata:** «¿En domingo?» **Damián:** «Los clientes no descansan, mi amor.» |
| 5 | Cochera | **Damián:** «Ya tengo los boletos. Tú, yo y toda la lana de mi esposa.» **Luz:** «¿Y ella no sospecha?» **Damián:** «Firmó sin leer.» |
| 6 | Sala | Renata lo oye todo por el monitor y sonríe. Al teléfono: «Ya cayó. Haz lo que acordamos.» |
| 7 | Cuarto de hotel | **Damián:** «¿Trajiste la llave?» Luz toca su collar. **Luz:** «Aquí la traigo, mi amor.» Abren la maleta. |
| 8 | Cuarto de hotel | La maleta está llena de pañales. **Damián:** «¿Pañales? ¿Dónde está mi dinero?» Renata en la puerta: «Donde siempre estuvo. A mi nombre.» |
| 9 | Cuarto de hotel | **Damián:** «¡Luz, dile algo!» Luz camina hacia Renata. **Luz:** «Perdón, jefa. Se tardó en caer.» **Renata:** «¿De verdad creíste que a la niñera la contrataste tú?» |
| 10 | Pasillo del hotel | Suena el monitor en la bolsa de Renata. **Voz de mujer:** «Luz, ¿la señora ya se lo creyó?» A Luz le escurre la cera. **Renata:** «Luz... te estás derritiendo.» Corte a negro. |

Pistas que regresan: el monitor (1, 6 y 10), la llave (7) y «te estás derritiendo» (3 y 10).

Modelo: Kling 4.0, reference-to-video, 720p, 10 s = 25 créditos por clip (Kling 3.0 Omni no entra en la prueba gratis). Créditos restantes: 4.

## Versión final (62.8 s)

Se redujo a 6 clips (`clips/01` a `06`): escenas 1, 2, 5, 6, 8 (con 7) y 9 con 10. El resultado es `la_ninera_parte1.mp4`.
Para rearmarlo: `python3 armar.py`. `tiempos.json` tiene los tiempos de cada palabra y `musica.py` hace la música.

## Versión 2 (61.9 s): `la_ninera_v2.mp4`

La versión 1 no se entendía. En esta, Renata narra la historia, hay rótulos de personaje, lugar y tiempo, y se quitó el giro final de Luz.
Orden: los cacha a las 3 a. m. → esconde el monitor → oye el plan → pañales en el hotel → "un mes antes" contrató a Luz → él se queda solo → pregunta final.
Imágenes nuevas: `imagenes/contrato.png` y `imagenes/derrotado.png`. Voz: Tamara (ElevenLabs), `narracion_renata.flac`.
Para rearmarla: `python3 armar_v2.py` (con `--reusar` conserva las tomas ya hechas).
Sin música: `la_ninera_v2_sin_musica.mp4` (`python3 armar_v2.py --reusar --sin-musica`, después de armar la versión normal).
Para editar en CapCut: carpeta `capcut/` (video limpio con voces, música y subtítulos .srt).
