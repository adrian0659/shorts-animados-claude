#!/usr/bin/env bash
# Deja el volumen listo para redes (-14 LUFS, pico -1 dB) sin volver a comprimir la imagen.
# Uso: bash final.sh out/video.mp4 out/FINAL.mp4
set -euo pipefail
ENTRA="${1:?falta el video}"; SALE="${2:-${1%.mp4}_final.mp4}"
ffmpeg -y -v error -i "$ENTRA" -c:v copy -af loudnorm=I=-14:TP=-1:LRA=11 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$SALE"
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of compact "$SALE"
echo "Listo: $SALE"
