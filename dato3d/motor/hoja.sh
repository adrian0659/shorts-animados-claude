#!/usr/bin/env bash
# Uso: bash motor/hoja.sh <proyecto> "t1,t2,..." [escala]  → <proyecto>/salida/hoja.jpg con las fotos en cuadrícula
set -e
cd "$(dirname "$0")/.."
P="$1"; T="$2"; E="${3:-0.5}"
rm -rf "$P/salida/fotos"
node motor/render.mjs "$P" --escala "$E" --fotos "$T" > /dev/null
N=$(ls "$P"/salida/fotos/*.jpg | wc -l); C=$(( N < 6 ? N : 6 )); F=$(( (N + C - 1) / C ))
ffmpeg -v error -y -pattern_type glob -i "$P/salida/fotos/t*.jpg" -vf "scale=270:480,tile=${C}x${F}" -frames:v 1 "$P/salida/hoja.jpg"
echo "$P/salida/hoja.jpg"
