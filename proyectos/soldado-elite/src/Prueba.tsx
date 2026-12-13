import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Persona, LEO, parpadeoEn } from "./personajes";
import { TextoGrande } from "./ui";

export const Prueba: React.FC = () => {
  const f = useCurrentFrame();
  const items: [keyof typeof LEO, any][] = [
    ["bebe", "enojado"], ["nino", "feliz"], ["ninoYeso", "feliz"],
    ["teen", "serio"], ["recluta", "determinado"], ["cuervo", "serio"], ["cuervoCasco", "determinado"],
  ];
  return (
    <AbsoluteFill style={{ background: "#efe6d4" }}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        {items.map(([k, e], i) => (
          <Persona key={k} x={200 + (i % 3) * 340} y={300 + Math.floor(i / 3) * 600} s={0.6} aspecto={LEO[k]} expr={e} parpadeo={parpadeoEn(f, i)} />
        ))}
        <Persona x={880} y={1500} s={0.6} aspecto={{ pelo: "corto", barba: true, gorro: "sombrero", ropa: "guardabosques", colorPelo: "#5a3a26" }} expr="neutral" />
        <Persona x={540} y={1500} s={0.6} aspecto={{ ropa: "enemigo", gorro: "casco", piel: "#c99a7a" }} expr="sorpresa" />
        <TextoGrande x={540} y={150} texto="EDAD 0" />
      </svg>
    </AbsoluteFill>
  );
};
