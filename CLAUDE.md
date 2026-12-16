# Instrucciones para Claude

## Generación de voz: preguntar siempre qué motor usar

Cada vez que haya que generar una voz (narración, voz en off, diálogo, clonar o diseñar una voz), **antes de generar nada** pregunta al usuario qué herramienta usar, con la herramienta de preguntas (AskUserQuestion) si está disponible:

1. **ElevenLabs** (conector en la nube): calidad alta y disponible en cualquier sesión, pero gasta créditos de ElevenLabs. Usa las herramientas `mcp__ElevenLabs__*` (voces de `creative_list_voices`, generación con `creative_generate_speech`).
2. **VoiceStudio** (local, gratis): solo funciona si la app VoiceStudio está abierta en la computadora del usuario y su servidor MCP responde en `http://localhost:3900/mcp/`. Usa las herramientas MCP `voicestudio` (`generate_speech`, `clone_voice`, `design_voice`, `list_voices`). Si no está disponible (p. ej. en una sesión en la nube sin la computadora conectada), dilo y ofrece ElevenLabs.

- Pregunta en cada generación, aunque se haya elegido un motor antes en la misma conversación. La única excepción es cuando el usuario diga explícitamente "usa siempre X en esta conversación" o nombre el motor en su petición.
- No elijas un motor por tu cuenta ni cambies a otro si falla: informa del error y vuelve a preguntar.
