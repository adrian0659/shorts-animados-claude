# Cajero: cómo sabe un cajero cuánto dinero te entrega (Flat 2D)

**Idea:** detrás de la ranura del cajero hay un sistema que consulta al banco, separa, recoge, revisa y cuenta billetes, y aparta los que fallan, para entregarte exactamente lo que pediste.

## Reparto (vectores planos, sin contorno, sombras en un tono más oscuro)
- **Leo** (personaje original): sudadera verde azulada (`#2aa198`, sombra `#1f7f78`), pantalón azul marino, zapatillas blancas, pelo castaño oscuro y piel media. Su brazo derecho gira desde el hombro: colgando, marcando el teclado (oscila) y levantando el fajo. Caras: `flat`, `o` (duda o sorpresa), `smile` y `grin` (boca abierta).
- **Cajero**: cuerpo gris claro, cabecera azul con icono de billete, pantalla, teclado de 9 teclas, ranura con luz verde y una ventana de rayos X que se abre para enseñar el mecanismo. La pantalla tiene estos estados: `idle` (billete), `wait` (tres puntos que se encienden en ciclo) y `ok` (verde con check).
- **Banco**: fachada de piedra con frontón, cuatro columnas y una moneda dorada con $. Estado `ok`: check verde.
- **Billete**: rectángulo redondeado en 4 colores (verde, azul, morado y naranja, uno por denominación), con marco y óvalo blancos.
- **Casete**: caja azul oscuro con la pila de billetes de su color y una etiqueta con el icono.
- **Banda transportadora**: franja oscura con rayas que avanzan y rodillos en los extremos.
- **Arco sensor**: luz verde con haz; en `alarm`, luz roja que parpadea.
- **Contador**: pantalla con números del 0 al 12. Estados: `n`, `ok` (verde con check) y `err` (rojo con !).
- **Bandeja de rechazo**: caja roja con una X que salta.

## Escenarios
- **Calle de día**: cielo, edificios lejanos, acera y bordillo. La **calle dorada** del final usa un cielo naranja.
- **Dentro de la máquina**: fondo azul noche con paneles y remaches.

## Composición (la cámara es el encuadre)
1. Gancho: Leo junto al cajero, con un ? encima.
2. El cajero en grande: su ventana de rayos X se abre y muestra engranajes que giran.
3. Cajero abajo a la izquierda y banco arriba a la derecha: puntos azules van por un arco y vuelven verdes.
4. Pantalla en grande con el check; zoom a la ranura y fundido a oscuro.
5. Interior: 4 casetes en fila.
6. Un casete en grande: el rodillo sube billetes uno por uno a la banda.
7. Banda con el sensor y la bandeja de rechazo: el billete torcido y el doble se ponen rojos y caen.
8. Contador y recibo: cuenta hasta 12 y aparece = ✓.
9. Primer plano del sensor: alarma roja y !.
10. La compuerta se abre, el billete cae a la bandeja y salta la X.
11. Calle dorada: el fajo sale de la ranura y llega a la mano de Leo.
12. Rayos X del cajero con el mecanismo en miniatura; Leo levanta el fajo y salen destellos.

## Lenguaje visual
Puntos azules = consulta; verde y check = aprobado; rojo y ! = error; X roja = rechazo. Cada aparición usa el rebote `f2Pop` de 0,45 s.

## Sonido
100 BPM en D, con la misma curva emocional que la versión 2.5D. Ambiente `wind` en la calle y `room` dentro.
