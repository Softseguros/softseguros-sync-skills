---
name: softseguros-sync-renovaciones
description: >-
  Arma el informe de renovaciones de una agencia con el MCP del Sincronizador de Softseguros
  (servidor «Softseguros Sync» / insurance-sync): qué pólizas vencen en un periodo, cuáles ya
  tienen la renovación emitida, cuáles siguen sin renovar, cuáles se perdieron, cuánta prima está
  en juego por moneda y por vendedor, y qué gestionar primero. Úsala cuando la persona pida un
  informe, resumen o seguimiento de renovaciones o vencimientos de la semana, del mes o de un rango,
  «qué se me vence y qué hago», priorizar renovaciones, preparar la reunión comercial o un reporte
  para el gerente, aunque no diga «informe». Para una sola consulta suelta («¿vence la póliza X?»)
  basta la skill softseguros-sync; no uses esta.
compatibility: >-
  Necesita el servidor MCP del Sincronizador conectado (https://sync-api.softseguros.com/mcp).
  Solo lee: no envía mensajes ni cambia pólizas. Lee antes la skill softseguros-sync si está
  instalada: esta la complementa.
metadata:
  version: "0.1.0"
  author: Softseguros
  mcp-server: insurance-sync
---

# Informe de renovaciones

Produce un informe que una persona de la agencia pueda usar tal cual: cuánto vence, qué ya está
resuelto, qué falta y por dónde empezar. Todo sale de `search_policies`, `get_policy` y
`search_payments`; el informe es de solo lectura.

Las reglas de identificadores, búsqueda y permisos son las de la skill `softseguros-sync`. Aquí
van las mínimas, por si no está instalada:

- `unique_key` es opaco: se copia de un resultado, nunca se arma, y no se muestra. Las pólizas se
  nombran por número, tomador y aseguradora.
- `carrier` es el slug en minúsculas (`sura`, `bolivar`, `hdi`…), no el nombre.
- Las fechas son `YYYY-MM-DD`. `limit` máximo 50; hay que pasar páginas con `page`.
- Si `search_policies` no aparece entre las tools, el servidor no está conectado: dilo y para.
- Este MCP no tiene teléfonos ni correos de clientes ni comisiones en pesos: están en la app.

## 1. Antes de consultar

Fija con la persona, preguntando solo lo que falte:

| Dato | Por defecto si no lo dice |
| --- | --- |
| Periodo (fechas de fin de vigencia) | Preguntar. «Esta semana» es lunes a domingo; «el mes» es el mes calendario. |
| Aseguradora | Todas. |
| Fecha de hoy | La del equipo de la persona; las agencias están casi todas en hora de Colombia. |
| Qué moneda es la principal | La que traiga `currency`; pesos colombianos si viene vacía. |

Escribe el periodo en el informe con sus fechas exactas. Si el periodo ya pasó, el informe mide
resultado («qué pasó con lo que venció»); si es futuro o corriente, mide gestión («qué falta»).

## 2. Qué consultar

Tres consultas sobre el mismo periodo (`end_date_from` / `end_date_to`, más `carrier` si aplica),
una por estado, porque `status` acepta un solo valor:

1. `status="active"`: vigentes que vencen en el periodo. Son las **por renovar** (una póliza sigue
   `active` hasta 10 días después de `end_date`: no es un error).
2. `status="renewed"`: vencen en el periodo y ya tienen vigencia sucesora.
3. Las que no continuaron: `status="expired"`, `status="not_renewed"` y `status="cancelled"`, una
   llamada por cada estado.

Para cada consulta lee `total` y `pages`, y trae todas las páginas. Si el total de las tres supera
unas 300 pólizas, no sigas a ciegas: di cuántas son y propón acotar por aseguradora o por semana.

Una `active` con `next_cycle_unique_key` lleno ya tiene sucesora: pásala a «ya renovadas» y, antes
de afirmarlo, confírmalo con `get_policy` sobre esa clave (debe verse `pre_renewal` o `active`
con `start_date` posterior). No cuentes una póliza en dos grupos.

Los estados y las reglas de cálculo están en [reglas-de-calculo.md](references/reglas-de-calculo.md).

## 3. Cartera (opcional, solo para las pendientes)

Si la persona quiere saber qué deben los clientes por renovar, `search_payments(policy_number=
<número exacto>)` por cada póliza pendiente y suma `balance` por moneda. Son muchas llamadas: con
más de unas 15 pendientes, ofrece hacerlo solo para las de mayor prima o las que vencen primero.
Una aseguradora que no reporta cartera devuelve vacío: dilo como «sin dato», no como «al día».

## 4. Cómo se arma el informe

Sigue la plantilla de [plantilla-informe.md](references/plantilla-informe.md): resumen, prioridad
inmediata, por renovar, ya renovadas, no continuaron, por vendedor, y notas de calidad de datos.
Las cifras salen de las reglas de cálculo; no redondees ni mezcles monedas.

Antes de entregar verifica:

- La suma de las filas de cada tabla es igual al total de su grupo, y la suma de los grupos igual
  al total de pólizas del periodo.
- Ninguna póliza está en dos grupos.
- Cada total de prima está separado por moneda.
- El informe dice el periodo, el filtro de aseguradora, la fecha de consulta y si algún grupo está
  incompleto (total mayor que lo traído, aseguradoras sin cartera).

## 5. Siguientes pasos que puedes ofrecer

Todos los ofrece, ninguno los ejecuta sin que la persona lo pida:

- Un borrador de mensaje a cada cliente por renovar, para que lo copie y lo envíe ella. Este MCP
  no envía nada y no trae los datos de contacto: deja marcadores como `[TELÉFONO]`. No inventes
  condiciones, descuentos ni valores de la renovación que el MCP no entrega.
- Asignar vendedor a las pólizas que salgan «sin vendedor»: es una escritura; sigue las reglas de
  la skill `softseguros-sync` (referencia `vendedores.md`): vista previa, lista antes y después y
  un «sí» explícito.
- Repetir el informe de un periodo ya pasado para ver qué se concretó.
- Entregar el informe como archivo (CSV o Excel) solo si tienes herramienta para crearlo; si no,
  entrégalo como tablas.

## Lo que este informe no puede decir

- Por qué un cliente no renovó, ni si cambió de aseguradora: el MCP no lo sabe.
- La comisión que se perderá: las comisiones en pesos no están aquí.
- Datos de contacto del cliente.
- Si una póliza «se va a renovar»: solo se sabe si ya hay sucesora emitida.
