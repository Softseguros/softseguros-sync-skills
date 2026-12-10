---
name: softseguros-sync-cartera
description: >-
  Arma el reporte de cartera y el plan de cobro de una agencia con el MCP del Sincronizador de
  Softseguros (servidor «Softseguros Sync» / insurance-sync): saldos pendientes por edad de mora,
  por cliente y por aseguradora, qué cuotas vencen pronto, a quién gestionar primero y borradores
  de mensajes de cobro para que la persona los envíe. Úsala cuando pidan un reporte, resumen o
  análisis de cartera, cartera vencida o en mora, «quién me debe», cuotas por vencer, priorizar el
  cobro, preparar la gestión de cobranza o un informe de cartera para el gerente, aunque no diga
  «reporte». Para una consulta suelta («¿cuánto debe este cliente?») basta la skill
  softseguros-sync; no uses esta.
compatibility: >-
  Necesita el servidor MCP del Sincronizador conectado (https://sync-api.softseguros.com/mcp).
  Solo lee: no envía mensajes ni registra cobros. Lee antes la skill softseguros-sync si está
  instalada: esta la complementa.
metadata:
  version: "0.1.0"
  author: Softseguros
  mcp-server: insurance-sync
---

# Reporte de cartera y plan de cobro

Entrega un reporte de cartera que la agencia pueda usar para cobrar: cuánto está pendiente,
qué tan vencido, de quién y por dónde empezar. Todo sale de `search_payments` (y `get_policy` si
hace falta el estado de la póliza). Es de solo lectura.

La cartera de aquí es **la que reporta cada aseguradora**: una cuota o recibo con su saldo y su
mora. No es un cobro hecho en el CRM ni lo que la agencia registró como recaudo. Dilo en el
reporte, porque la persona puede estar pensando en el otro.

Reglas mínimas, por si la skill `softseguros-sync` no está instalada:

- `unique_key` es opaco: se copia de un resultado, nunca se arma, y no se muestra.
- `carrier` es el slug en minúsculas (`sura`, `bolivar`, `hdi`…), no el nombre.
- Fechas `YYYY-MM-DD`; `limit` máximo 50; hay que pasar páginas con `page`.
- `status` de `search_payments` es el texto exacto de cada aseguradora, sin lista cerrada: busca
  primero sin él y mira qué valores aparecen.
- Si `search_payments` no aparece entre las tools, el servidor no está conectado: dilo y para.
- Este MCP no tiene teléfonos ni correos de clientes ni datos bancarios de la agencia.

## 1. Antes de consultar

| Dato | Por defecto si no lo dice |
| --- | --- |
| Fecha de corte (hoy) | Preguntar. Las agencias están casi todas en hora de Colombia. |
| Aseguradora | Todas; si el total pasa de 200 filas, pedir que la acote. |
| Qué quiere ver | Vencida y por vencer en los próximos 30 días. |
| Moneda principal | La de `currency`; pesos colombianos si viene vacía. |

## 2. Qué consultar

`search_payments` no tiene orden por saldo ni por mora: para clasificar o hacer un ranking hay que
traer **todas** las filas del filtro. Por eso se consulta por tramos de fecha de vencimiento
(`due_date_from` / `due_date_to`) y se pasan todas las páginas:

1. Vencida: `due_date_to` = ayer (la fecha de corte menos un día), sin `due_date_from`.
2. Por vencer: `due_date_from` = hoy, `due_date_to` = hoy más 30 días.

Primero una llamada con `limit=1` por tramo para leer `total`. Si el total de vencida supera unas
200 filas, di cuántas son y propón acotar por aseguradora o por rango de mora; no armes un ranking
con una página y lo presentes como completo. Mira los valores de `status` que aparecen antes de
filtrar por uno; excluye lo que sea `canonical_status = "cancelled"` del saldo exigible y repórtalo
aparte.

Las reglas de cálculo y los tramos de edad están en
[reglas-de-calculo.md](references/reglas-de-calculo.md).

## 3. Cómo se arma el reporte

Sigue [plantilla-reporte.md](references/plantilla-reporte.md): resumen, edades de la cartera,
por aseguradora, prioridad de cobro por cliente, cuotas por vencer, y notas sobre los datos.

Antes de entregar verifica:

- La suma de las filas de cada tabla es igual al total de su grupo.
- Cada saldo está separado por moneda; ninguna mezcla.
- Ninguna cuota está en dos tramos de edad.
- Se dice la fecha de corte, el filtro y qué aseguradoras no reportan cartera.
- Se dice cuántas filas trajiste frente al `total` de cada consulta.

Si la herramienta para hacer cuentas está disponible (código), úsala para sumar; si no, suma dos
veces y compara.

## 4. Mensajes de cobro (solo borradores)

Si la persona los pide, redacta un borrador por cliente según su tramo de edad, usando
[mensajes-de-cobro.md](references/mensajes-de-cobro.md). Este MCP no envía nada y no trae el
contacto: deja marcadores `[TELÉFONO]`, `[CANAL DE PAGO]`. No inventes recargos, fechas límite de
cancelación ni intereses: cada aseguradora tiene los suyos y no están en el MCP. La persona revisa
y envía.

## 5. Lo que este reporte no puede decir

- Si el cliente ya pagó y la aseguradora aún no lo refleja: el saldo es el que la aseguradora
  reporta.
- Cuándo se cancelará una póliza por mora: cada aseguradora tiene su plazo y no está aquí.
- Comisiones ni recaudo propio de la agencia: están en la app y en el CRM.
- Datos de contacto del cliente.
- Que una aseguradora «no tiene cartera»: algunas no la reportan, y vacío significa «sin dato».
