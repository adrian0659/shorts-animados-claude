// Guion del piloto "¿Y si nacieras soldado de élite?" (personaje original: Leo Navarro, alias Cuervo).
// Cada escena tiene sus frases; los subtítulos se reparten dentro de la escena según su largo.
// Los tiempos de cada escena están en tiempos.json (estimados hasta que llegue la voz grabada).

export type EscenaId =
  | "gancho"
  | "edad0"
  | "edad7"
  | "edad15"
  | "edad18"
  | "edad24"
  | "edad27"
  | "edad30"
  | "final";

export const GUION: { id: EscenaId; frases: string[] }[] = [
  { id: "gancho", frases: ["¿Y si nacieras para convertirte en el soldado más temido del mundo?"] },
  {
    id: "edad0",
    frases: [
      "Edad cero.",
      "Leo Navarro nace en un pueblo de montaña.",
      "No llora...",
      "solo mira a todos con el ceño fruncido.",
    ],
  },
  {
    id: "edad7",
    frases: [
      "Edad siete.",
      "Mientras los otros niños juegan, él escala la torre de agua del pueblo.",
      "Baja con un brazo roto...",
      "y una sonrisa.",
    ],
  },
  {
    id: "edad15",
    frases: [
      "Edad quince.",
      "Su padre, guardabosques, le enseña a moverse sin hacer ruido.",
      "Leo aprende a desaparecer.",
    ],
  },
  {
    id: "edad18",
    frases: [
      "Edad dieciocho. Se enlista.",
      "En la primera prueba empiezan cien reclutas.",
      "Solo terminan tres.",
      "Él llega primero.",
    ],
  },
  {
    id: "edad24",
    frases: [
      "Edad veinticuatro.",
      "Lo eligen para una unidad que, oficialmente, no existe.",
      "Le dan un nuevo nombre:",
      "Cuervo.",
    ],
  },
  {
    id: "edad27",
    frases: [
      "Edad veintisiete. Una misión sale mal.",
      "Su equipo queda atrapado tras las líneas enemigas.",
      "Cuervo los saca a todos...",
      "cargando a uno en la espalda.",
    ],
  },
  {
    id: "edad30",
    frases: [
      "Edad treinta.",
      "Nadie conoce su cara.",
      "Pero cuando su nombre suena en la radio...",
      "el enemigo se retira.",
    ],
  },
  {
    id: "final",
    frases: ["¿Quieres saber qué pasó en su última misión?", "Síguenos para la parte dos."],
  },
];
