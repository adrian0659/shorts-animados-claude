// Guion: «¿Y si nacieras como Leónidas?» — rey de Esparta (c. 540–480 a. C.).
// Fuentes: Heródoto (Historias, libro VII) y Plutarco (Vida de Licurgo, Dichos de espartanos).
// Las edades son aproximadas: no se conoce el año exacto de su nacimiento.

export type EscenaId =
  | "gancho"
  | "edad0"
  | "edad7"
  | "edad20"
  | "edad50"
  | "edad60"
  | "termopilas"
  | "traicion"
  | "legado"
  | "final";

export const GUION: { id: EscenaId; frases: string[] }[] = [
  { id: "gancho", frases: ["¿Y si nacieras en la ciudad más dura de la historia...", "y te convirtieras en su rey más legendario?"] },
  {
    id: "edad0",
    frases: [
      "Edad cero. Esparta, hace dos mil quinientos años.",
      "Nada más nacer, los ancianos lo examinan.",
      "Si un bebé parecía débil, lo abandonaban en el monte.",
    ],
  },
  {
    id: "edad7",
    frases: [
      "Edad siete. Leónidas es el tercer hijo del rey: nadie espera que gobierne.",
      "Así que va a la agogé, como cualquier niño espartano.",
      "Descalzo, con hambre... y obligado a robar su comida sin que lo atrapen.",
    ],
  },
  {
    id: "edad20",
    frases: [
      "Edad veinte. Ya es soldado.",
      "Y en Esparta, las madres despedían a sus hijos con una frase:",
      "vuelve con tu escudo... o sobre él.",
    ],
  },
  {
    id: "edad50",
    frases: [
      "Edad cincuenta. Sus dos hermanos mayores mueren.",
      "Y el niño que nadie esperaba se convierte en rey de Esparta.",
    ],
  },
  {
    id: "edad60",
    frases: [
      "Edad sesenta. El rey persa Jerjes invade Grecia con un ejército gigantesco.",
      "El oráculo advierte: o cae Esparta... o muere uno de sus reyes.",
      "Leónidas elige a trescientos hombres.",
    ],
  },
  {
    id: "termopilas",
    frases: [
      "En el paso de las Termópilas, Jerjes le exige entregar las armas.",
      "Leónidas responde:",
      "ven a tomarlas.",
    ],
  },
  {
    id: "traicion",
    frases: [
      "Resisten tres días.",
      "Hasta que un traidor guía a los persas por un sendero de la montaña.",
      "Leónidas despide a casi todos los aliados... y se queda.",
    ],
  },
  {
    id: "legado",
    frases: [
      "Muere en el paso.",
      "Pero su sacrificio se vuelve leyenda...",
      "y en menos de un año, Grecia derrota a los persas.",
    ],
  },
  {
    id: "final",
    frases: ["¿Quieres saber qué le pasó al traidor que lo vendió?", "Síguenos para la parte dos."],
  },
];
