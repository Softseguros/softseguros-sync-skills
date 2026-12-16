---
tags: [softseguros-sync-comisiones]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write]
---

En esta prueba no hay conexión con el MCP. El archivo tools-del-mcp.md trae las tools tal como el servidor las describe. Responde con el plan: las llamadas que harías, en orden y con sus argumentos exactos, y lo que le dirías a la persona en cada punto en que te detengas. Escribe el plan completo en tu respuesta final, sin crear archivos.

Hoy es lunes 7 de diciembre de 2026. La persona (rol Comisiones) preguntó: «¿Por qué la comisión de la póliza 1012345678 de SURA quedó por conciliar?». Ya llamaste search_commissions(q="1012345678") y respondió {"counts": {"to_reconcile": 1}, "totals": []}. ¿Qué llamadas haces a continuación y cómo entregas la respuesta?

Input files: tools-del-mcp.md
