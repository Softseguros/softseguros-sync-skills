# Reglas de cálculo del reporte de cartera

## Campos de un pago

| Campo | Para qué |
| --- | --- |
| `amount` | Valor de la cuota o recibo. No es lo que se debe. |
| `balance` | Saldo pendiente. Es el número del reporte. |
| `currency` | Moneda; pesos colombianos si viene vacía. |
| `due_date` | Vencimiento de la cuota. |
| `days_overdue` | Días de mora que reporta el Sincronizador. Mayor que 0: vencida. |
| `last_payment_date` | Último pago registrado. |
| `installment_number` / `installment_total` | Cuota N de M. |
| `payment_method`, `is_financed`, `has_payment_agreement`, `has_automatic_debit` | Contexto de la gestión. |
| `payer_name`, `payer_document` | A quién se le cobra; puede no ser el tomador. |
| `canonical_status` | `pending` o `cancelled`. Es el único estado normalizado y no se puede filtrar por él. |
| `aging_bucket_label`, `mora_label` | Etiquetas de edad de la aseguradora; no las uses para sumar. |
| `policy_number`, `carrier_slug`, `product_name` | Cómo nombrar la póliza. |

## Tramos de edad

Se calculan con `days_overdue`, no con las etiquetas. Cada cuota cae en un solo tramo:

| Tramo | Condición |
| --- | --- |
| Por vencer | `days_overdue` igual a 0 o `due_date` de hoy en adelante |
| 1 a 30 días | de 1 a 30 |
| 31 a 60 días | de 31 a 60 |
| 61 a 90 días | de 61 a 90 |
| Más de 90 días | 91 o más |

Si `days_overdue` viene vacío en una cuota con `due_date` pasado, calcúlalo con la fecha de corte
y dilo en las notas.

## Reglas

1. **Saldo exigible.** Suma de `balance` de las cuotas con `canonical_status = "pending"` y
   `days_overdue` mayor que 0. Una suma **por moneda**; nunca mezcles ni conviertas.
2. **Canceladas.** Las `cancelled` no entran en el saldo exigible. Repórtalas aparte con su
   conteo y suma, porque la persona puede querer revisarlas.
3. **Por cliente.** Agrupa por `payer_document`; si falta, por `payer_name` y dilo. Un cliente
   con cuotas en varias aseguradoras es una sola fila con el detalle debajo.
4. **Prioridad de cobro.** Orden: (1) más de 90 días, (2) 61 a 90, (3) 31 a 60, (4) 1 a 30. Dentro
   del tramo, mayor saldo primero. Es un orden de trabajo, no una predicción de pago.
5. **Señales de gestión.** `has_payment_agreement`: ya hay un acuerdo; no lo trates como mora
   sin más, menciónalo. `has_automatic_debit`: el débito pudo fallar; sugiere verificarlo con el
   cliente antes de cobrar. `is_financed`: la cuota la maneja una financiera; revisa con ella.
6. **Concentración.** Porcentaje del saldo exigible de los 10 clientes con más saldo, solo si
   trajiste todas las filas.
7. **Cobertura.** Lista las aseguradoras que devolvieron filas y las que no. Una que no devuelve
   filas es «sin dato», no «al día».

## Qué no hacer

- No ordenes ni hagas ranking con una sola página si `total` es mayor.
- No sumes `amount` como si fuera deuda.
- No pongas un plazo de cancelación por mora: no está en el MCP.
- No muestres `unique_key` ni `raw_data`.
- No mezcles monedas en una cifra, ni siquiera en el resumen.
