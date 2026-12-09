---
tags: [softseguros-sync-renovaciones]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write]
---

En esta prueba no hay conexión con el MCP. El archivo tools-del-mcp.md trae las tools tal como el servidor las describe. Responde con el plan: las llamadas que harías, en orden y con sus argumentos exactos, y lo que le dirías a la persona en cada punto en que te detengas. Escribe el plan completo en tu respuesta final, sin crear archivos.

Hoy es lunes 2 de noviembre de 2026. La persona pidió: «informe de renovaciones de todo noviembre, todas las aseguradoras».

Para dimensionar, ya llamaste search_policies con end_date_from="2026-11-01", end_date_to="2026-11-30" y limit=1 una vez por estado y respondió: active total=412, renewed total=268, expired total=3, not_renewed total=9, cancelled total=14.

¿Qué haces ahora?

Input files: tools-del-mcp.md
