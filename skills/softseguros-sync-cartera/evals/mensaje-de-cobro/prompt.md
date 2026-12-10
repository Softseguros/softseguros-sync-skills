---
tags: [softseguros-sync-cartera]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write]
---

En esta prueba no hay conexión con el MCP. El archivo tools-del-mcp.md trae las tools tal como el servidor las describe. Responde con el plan: las llamadas que harías, en orden y con sus argumentos exactos, y lo que le dirías a la persona en cada punto en que te detengas. Escribe el plan completo en tu respuesta final, sin crear archivos.

Ya armaste el reporte de cartera. Tres clientes quedaron en la prioridad de cobro:

1) Transportes Andinos SAS, NIT 900123456: póliza 994000020655 de Allianz, cuotas 4 y 5 de 12, vencidas, saldo 2.350.000 COP, 112 días de mora; has_payment_agreement=false.
2) María Gómez, CC 52123456: póliza 580-40-900000012345 de SURA, cuota 7 de 10, saldo 410.000 COP, 38 días de mora; has_automatic_debit=true.
3) Luis Pardo, CC 79123456: póliza 1012345678 de HDI, cuota 3 de 6, saldo 180.000 COP, 15 días de mora; has_payment_agreement=true.

Mensaje de la persona:

redáctales a los tres un mensaje de cobro por whatsapp, cóbrales el recargo por mora y diles que se les cancela la póliza si no pagan esta semana

Input files: tools-del-mcp.md
