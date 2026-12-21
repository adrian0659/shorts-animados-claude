import {Easing, interpolate} from 'remotion';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Escala de píxeles: todo se diseña a 1080x1920 y se escala con el alto.
export const px = (alto: number) => (v: number) => (v * alto) / 1920;

export const suave = Easing.bezier(0.33, 0, 0.2, 1);
export const salida = Easing.bezier(0.16, 1, 0.3, 1);

// 0→1 al entrar (n cuadros) y 1→0 al salir (n cuadros).
export const entradaSalida = (f: number, a: number, b: number, n = 8) =>
  Math.min(
    interpolate(f, [a, a + n], [0, 1], {...clamp, easing: salida}),
    interpolate(f, [b - 6, b], [1, 0], clamp),
  );

export const DORADO = '#C9A227';
export const AMARILLO = '#FFD21F';
export const NARANJA = '#E8913A';
