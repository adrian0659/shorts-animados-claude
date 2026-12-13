import { continueRender, delayRender, staticFile } from "remotion";
import { FUENTE } from "./ui";

if (typeof document !== "undefined") {
  const h = delayRender("fuente");
  const ff = new FontFace(FUENTE, `url(${staticFile("lilita.woff2")}) format("woff2")`);
  ff.load()
    .then((f) => {
      document.fonts.add(f);
      continueRender(h);
    })
    .catch((e) => {
      console.error("fuente", e);
      continueRender(h);
    });
}
