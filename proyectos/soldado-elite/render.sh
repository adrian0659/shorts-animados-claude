#!/bin/bash
# Uso: ./render.sh still <Composición> <frame> <salida.png>   |   ./render.sh video
CHROME=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
[ -x "$CHROME" ] || CHROME=""
OPT=${CHROME:+--browser-executable=$CHROME}
if [ "$1" = "still" ]; then
  npx remotion still src/index.ts "$2" "$4" --frame="$3" $OPT --scale=${5:-0.5} --log=error
else
  npx remotion render src/index.ts SoldadoElite out/soldado-elite.mp4 $OPT --concurrency=4 --log=error --crf=20
fi
