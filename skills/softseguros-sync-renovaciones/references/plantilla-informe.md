# Plantilla del informe de renovaciones

Usa esta estructura, en este orden. Quita una sección solo si está vacía y dilo en una línea
(«No hubo pólizas canceladas en el periodo»). Los números salen de
[reglas-de-calculo.md](reglas-de-calculo.md).

## Contenido

- [Encabezado](#encabezado)
- [1. Resumen](#1-resumen)
- [2. Prioridad inmediata](#2-prioridad-inmediata)
- [3. Por renovar](#3-por-renovar)
- [4. Ya renovadas](#4-ya-renovadas)
- [5. No continuaron](#5-no-continuaron)
- [6. Por vendedor](#6-por-vendedor)
- [7. Notas sobre los datos](#7-notas-sobre-los-datos)
- [8. Siguientes pasos](#8-siguientes-pasos)

## Encabezado

```
Informe de renovaciones · <periodo con fechas> · <aseguradora o «todas»>
Consultado el <fecha de hoy>. Vigencias que vencen en el periodo (una póliza renovada cuenta una vez por vigencia).
```

## 1. Resumen

Una tabla corta y una frase.

| | Vigencias | Prima (por moneda) |
| --- | --- | --- |
| Vencen en el periodo | N | … |
| Ya renovadas | N | … |
| Por renovar | N | … |
| No continuaron | N | … |

La frase dice lo más importante en palabras de la agencia: «De 48 vigencias que vencen, 31 ya
tienen renovación emitida y 14 siguen por renovar, 6 de ellas vencen en los próximos 7 días». Si
el periodo ya cerró, agrega la tasa de renovación con su fórmula.

## 2. Prioridad inmediata

Las por renovar de los dos primeros tramos de prioridad (vencidas en gracia y las de 7 días o
menos), con: número de póliza, tomador, aseguradora, producto, vence, días, prima, vendedor,
saldo pendiente si lo consultaste. Máximo 15 filas; si hay más, di cuántas faltan.

## 3. Por renovar

Las demás por renovar, agrupadas por aseguradora, con las mismas columnas. Termina cada grupo con
su subtotal de prima por moneda.

## 4. Ya renovadas

Solo conteo y prima por aseguradora, y la lista si la persona la pide. Es el resultado, no hay
nada que gestionar.

## 5. No continuaron

`expired`, `not_renewed` y `cancelled` en tablas separadas, con motivo cuando el MCP lo trae
(`source_status`, `cancellation_date`). No expliques por qué el cliente se fue: no se sabe.

## 6. Por vendedor

| Vendedor | Por renovar | Ya renovadas | No continuaron | Prima por renovar |
| --- | --- | --- | --- | --- |

Incluye la fila «Sin vendedor». Advierte que una póliza con dos vendedores suma en ambos.

## 7. Notas sobre los datos

Siempre, en viñetas cortas:

- Cuántas vigencias trajiste frente al `total` de cada consulta, si alguna quedó incompleta.
- Aseguradoras sin cartera en el MCP, si usaste saldos.
- Pólizas sin prima informada, sin vendedor o con estado `pending` / `unknown`.
- Que el estado «vigente» incluye hasta 10 días de gracia después del fin de vigencia.

## 8. Siguientes pasos

Ofrece de la lista de la skill (mensajes, asignar vendedores, repetir un periodo, archivo). Una
línea cada uno y espera a que la persona elija.
