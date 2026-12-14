import React from "react";
import { AbsoluteFill } from "remotion";
import { Persona, LEONIDAS, OTROS, Aspecto } from "./personajes";

export const Prueba: React.FC = () => {
  const items: Aspecto[] = [LEONIDAS.bebe, LEONIDAS.nino, LEONIDAS.joven, LEONIDAS.jovenCasco, LEONIDAS.rey, LEONIDAS.reyCasco, LEONIDAS.viejo, LEONIDAS.viejoCasco, OTROS.anciano, OTROS.madre, OTROS.oraculo, OTROS.jerjes, OTROS.persa, OTROS.traidor, OTROS.padreRey];
  return (
    <AbsoluteFill style={{ background: "#efe6d4" }}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        {items.map((a, i) => (
          <Persona key={i} x={180 + (i % 3) * 360} y={230 + Math.floor(i / 3) * 370} s={0.55} aspecto={a} expr={i % 2 ? "serio" : "determinado"} />
        ))}
      </svg>
    </AbsoluteFill>
  );
};
