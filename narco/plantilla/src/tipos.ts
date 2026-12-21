// Formato de public/plan.json. Todos los tiempos van en SEGUNDOS.
// Los tiempos de los rótulos (desde/hasta) son relativos al inicio de su escena.

export type Movimiento =
  | 'acercar' | 'alejar' | 'izquierda' | 'derecha' | 'subir' | 'bajar' | 'quieto';

export type Entrada = 'corte' | 'fundido' | 'flash' | 'golpe';

export type Posicion = 'arriba' | 'centro' | 'abajo';

export type Rotulo =
  | {tipo: 'titulo'; titulo: string; sub?: string; posicion?: Posicion; desde?: number; hasta?: number}
  | {tipo: 'cita'; arriba?: string; abajo: string; posicion?: Posicion; desde?: number; hasta?: number}
  | {tipo: 'polaroid'; img: string; nombre: string; lado?: 'izq' | 'der'; y?: number; desde?: number; hasta?: number}
  | {tipo: 'dato'; texto: string; y?: number; desde?: number; hasta?: number}
  | {tipo: 'cifra'; numero: number; prefijo?: string; sufijo?: string; texto?: string; posicion?: Posicion; desde?: number; hasta?: number}
  | {tipo: 'fuente'; texto: string; desde?: number; hasta?: number};

export type Vista = {centro: [number, number]; ancho: number};

export type Ruta = {
  de: string | [number, number];
  a: string | [number, number];
  icono?: 'avion' | 'auto' | 'lancha' | 'ninguno';
  curva?: number;     // -0.5..0.5, cuánto se curva la línea
  desde?: number;     // segundos desde el inicio de la escena
  duracion?: number;  // segundos que tarda en dibujarse
};

export type Punto = {
  nombre: string;              // nombre en ciudades.json (o etiqueta si das coord)
  coord?: [number, number];
  etiqueta?: string | false;   // texto a mostrar (por defecto el nombre)
  color?: 'rojo' | 'blanco' | 'dorado';
  desde?: number;
};

type Base = {
  inicio: number;
  fin: number;
  texto?: string;          // fragmento de la narración (lo usa sincronizar.py)
  entrada?: Entrada;
  sfx?: string;            // nombre de un archivo en public/sonidos/ (sin .wav)
  rotulos?: Rotulo[];
};

export type EscenaImagen = Base & {
  tipo: 'imagen';
  img: string;                 // ruta dentro de public/ (img/01.jpg)
  mov?: Movimiento;
  fuerza?: number;             // cuánto se mueve (1 = normal)
  foco?: [number, number];     // 0..1, punto hacia el que acerca (x, y)
  ilustrativa?: boolean;       // muestra «IMAGEN ILUSTRATIVA» (por defecto true)
  etiqueta?: string;           // cambia ese texto: «FOTO: DEA», «IMAGEN DE ARCHIVO» (fotos reales)
  marco?: 'normal' | 'ovalo';  // ovalo = viñeta blanca de ficha policial
  grado?: 'frio' | 'calido' | 'neutro' | 'noche';
};

export type EscenaMapa = Base & {
  tipo: 'mapa';
  titulo?: string;
  fecha?: string;
  vista: Vista;
  vistaFinal?: Vista;
  resaltar?: string[];         // estados (nombre exacto del geojson)
  puntos?: Punto[];
  rutas?: Ruta[];
  fuente?: string;
};

export type Escena = EscenaImagen | EscenaMapa;

export type Plan = {
  titulo?: string;
  fps?: number;
  ancho?: number;
  alto?: number;
  voz?: string;
  volVoz?: number;
  musica?: string;
  volMusica?: number;
  cola?: number;               // segundos extra al final
  escenas: Escena[];
};
