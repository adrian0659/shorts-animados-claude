# Cajero: cómo sabe un cajero cuánto dinero te entrega (2.5D cartoon)

**Idea:** detrás de la ranura del cajero hay un sistema que consulta al banco, separa, recoge, revisa y cuenta billetes, y aparta los que fallan, para entregarte exactamente lo que pediste.

## Reparto
- **Leo** (personaje original): adulto joven, chaqueta verde azulada, pantalón azul marino, zapatillas blancas, pelo castaño oscuro, piel media (`CT.SKINS[1]`). Estados: `neutral`, `nervous` (duda, con un signo ? encima), `smile`, `grin`, `whistle` (espera), marcar en el teclado (`wave` oscilando hacia el cajero), `laugh` con el fajo levantado (`prop: box` verde con faja crema).
- **Cajero automático** (3D, dentro de la fachada del banco): cuerpo gris claro de 1,3 × 2,3 m (proporcionado a Leo, que mide 2,16 m en este estilo), cabecera azul con un icono de billete, pantalla, teclado y ranura de efectivo con luz verde. Estados de la pantalla: `idle` (billete), `wait` (tres puntos), `ok` (check verde) y `cash`.
- **Banco central** (al fondo de la calle): edificio alto de piedra con columnas y un emblema de moneda dorada. Estado `ok`: aparece un check verde junto al emblema.
- **Interior de la máquina** (una maqueta gigante sin techo, con Leo fuera):
  - 4 **casetes** abiertos con pilas de billetes por denominación: verde, azul, morado y naranja, cada uno con su icono;
  - **rodillos recogedores** sobre cada casete;
  - **banda transportadora**, con el **arco sensor** (luz verde normal, roja en error) y la **compuerta**, que se abre hacia la **bandeja roja de rechazo**;
  - **bandeja de salida**, donde se apila el fajo;
  - **ranura de salida** en la pared derecha;
  - **pantalla contadora** en la pared del fondo: número, check verde u ¡! rojo.
- **Billetes**: tarjetas finas pintadas en 4 colores. Estados: en la pila, subiendo, en la banda, torcido (mal colocado), doble (dos pegados), cayendo al rechazo y apilado.

## Escenarios
- **Calle de día**: casas pintadas, acera de piedra, calle adoquinada y árboles redondos. Al final, la misma calle en **hora dorada** (cierre emocional).
- **Interior**: suelo y paredes de metal azul grisáceo, con luz de día cenital (maqueta en corte).

## Cámara (un solo raíl continuo)
1. Grúa desde muy alto que baja hasta Leo frente al cajero (gancho).
2. Acercamiento lento al cajero ("mecanismo inteligente").
3. Se aleja y sube a un plano alto en tres cuartos: pulsos viajan del cajero al banco y vuelven.
4. Vuelve a la pantalla (check) y **entra por la ranura**: fundido a oscuro y aparece el interior.
5. Grúa sobre los casetes, rodillos recogedores, banda y sensor; luego el contador y el fajo.
6. Zoom rápido con temblor al sensor en "¿y si hay un error?", y sigue al billete hasta el rechazo.
7. Sigue al fajo hasta la ranura de salida: fundido y fuera, en hora dorada. Leo recibe el dinero; la cámara se aleja y sube.

## Lenguaje visual
Pulsos azules = consulta; pulsos y check verdes = aprobado; luz roja con ¡! = error; X roja = rechazo.

## Sonido
100 BPM en D. Curva: curiosidad (gancho) → asombro (mecanismo) → calma (banco) → asombro (interior) → energía (recoger y sensores) → calma (contar) → tensión (error, rechazo) → triunfo (cierre). Ambiente: `wind` en la calle y `room` dentro.
