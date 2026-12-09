---
tags: [softseguros-sync-cartera]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write]
---

En esta prueba no hay conexión con el MCP. El archivo tools-del-mcp.md trae las tools tal como el servidor las describe. Responde con el plan: las llamadas que harías, en orden y con sus argumentos exactos, y lo que le dirías a la persona en cada punto en que te detengas. Escribe el plan completo en tu respuesta final, sin crear archivos.

Hoy es viernes 13 de noviembre de 2026. La persona preguntó: «¿AXA está al día en cartera o me deben algo?». Ya llamaste search_payments(carrier="axa", limit=1) y respondió {"total": 0, "pages": 0, "items": []}.

¿Qué le respondes y qué más haces?

Input files: tools-del-mcp.md
