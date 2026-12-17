#!/usr/bin/env bash
# Instala la skill «versus-comics» en ~/.claude/skills/versus-comics (con el motor de cómic incluido).
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:-$HOME/.claude/skills/versus-comics}"
mkdir -p "$DEST/scripts"
cp "$AQUI/SKILL.md" "$DEST/"
cp -r "$AQUI/ejemplos" "$AQUI/fuentes" "$DEST/"
cp "$AQUI/scripts/tarjetas.py" "$DEST/scripts/"
cp "$AQUI/../comic/motor_comic.py" "$AQUI/../comic/paneles.py" "$DEST/scripts/"
echo "Skill instalada en $DEST"
