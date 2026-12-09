# Plantilla del reporte de cartera

Orden fijo. Quita una sección solo si está vacía y dilo en una línea. Las cifras salen de
[reglas-de-calculo.md](reglas-de-calculo.md).

## Contenido

- [Encabezado](#encabezado)
- [1. Resumen](#1-resumen)
- [2. Edades de la cartera](#2-edades-de-la-cartera)
- [3. Por aseguradora](#3-por-aseguradora)
- [4. Prioridad de cobro](#4-prioridad-de-cobro)
- [5. Cuotas por vencer](#5-cuotas-por-vencer)
- [6. Canceladas aparte](#6-canceladas-aparte)
- [7. Notas sobre los datos](#7-notas-sobre-los-datos)
- [8. Siguientes pasos](#8-siguientes-pasos)

## Encabezado

```
Reporte de cartera · corte al <fecha> · <aseguradora o «todas»>
Cartera que reportan las aseguradoras: no incluye el recaudo registrado en el CRM.
```

## 1. Resumen

| | Cuotas | Saldo (por moneda) |
| --- | --- | --- |
| Vencida | N | … |
| Por vencer en 30 días | N | … |

Una frase en palabras de la agencia: «La cartera vencida es de $X en 87 cuotas de 54 clientes; el
62 % tiene más de 60 días». Agrega la concentración de los 10 clientes con más saldo si trajiste
todas las filas.

## 2. Edades de la cartera

| Tramo | Cuotas | Clientes | Saldo | % del saldo vencido |
| --- | --- | --- | --- | --- |
| 1 a 30 días | | | | |
| 31 a 60 días | | | | |
| 61 a 90 días | | | | |
| Más de 90 días | | | | |

Una tabla por moneda si hay más de una.

## 3. Por aseguradora

Aseguradora, cuotas vencidas, saldo vencido y la mora máxima. Pon al final las aseguradoras que no
devolvieron filas, marcadas «sin dato».

## 4. Prioridad de cobro

Tabla por cliente, en el orden de prioridad, máximo 20 filas (di cuántos faltan):

| Cliente | Documento | Cuotas | Saldo | Mora máxima | Aseguradoras | Señales |
| --- | --- | --- | --- | --- | --- | --- |

«Señales»: acuerdo de pago, débito automático, financiada. Debajo, el detalle de cuotas de los
tres primeros: póliza, cuota N de M, vencimiento, saldo, días.

## 5. Cuotas por vencer

Por semana de los próximos 30 días: cuántas y qué saldo. Sirve para avisar antes de que venzan.

## 6. Canceladas aparte

Conteo y suma de las cuotas `cancelled`, por si la persona quiere revisarlas. No entran en
ninguna cifra anterior.

## 7. Notas sobre los datos

Siempre, en viñetas:

- Filas traídas frente al `total` de cada consulta.
- Aseguradoras sin datos de cartera.
- Cuotas sin `days_overdue` calculadas con la fecha de corte.
- Clientes agrupados por nombre porque no traían documento.
- Que el saldo es el que reporta la aseguradora y puede no reflejar un pago muy reciente.

## 8. Siguientes pasos

Ofrece: borradores de mensajes por tramo, el detalle de un cliente o de una aseguradora, o repetir
el corte a otra fecha. Una línea cada uno; espera a que la persona elija.
