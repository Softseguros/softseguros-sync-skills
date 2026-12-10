# Reglas de cálculo del informe de renovaciones

Todo número del informe sale de estas reglas. Si una regla no alcanza para una pregunta, dilo en
vez de improvisar.

## Estados de una póliza

| `status` | Palabras de la agencia | Grupo del informe |
| --- | --- | --- |
| `active` | Vigente (sigue así hasta 10 días después de `end_date`) | Por renovar, salvo que tenga sucesora |
| `pre_renewal` | Renovación emitida que aún no empieza | Es la sucesora: no cuenta como póliza que vence |
| `renewed` | Ya renovada: esa vigencia tiene sucesora | Ya renovada |
| `expired` | Pasó el plazo de gracia sin renovación | No continuó |
| `not_renewed` | La aseguradora la reportó como no renovada | No continuó |
| `cancelled` | Cancelada (`cancellation_date`) | No continuó; aparte de las demás |
| `pending`, `unknown` | Sin estado claro | Se listan aparte con su `source_status` |

Una misma póliza aparece una vez por vigencia: la de 2025 y su renovación de 2026 son dos filas
con el mismo número y distinta `start_date`. El informe cuenta **vigencias que vencen en el
periodo**, no pólizas distintas; dilo así.

## Reglas

1. **Universo.** Las vigencias con `end_date` dentro del periodo, en los estados de la tabla.
   La suma de los grupos es el total del periodo.
2. **Por renovar.** `status="active"` sin `next_cycle_unique_key`. Si la tiene, pasa a «ya
   renovadas» tras confirmar la sucesora con `get_policy`.
3. **Días para vencer.** `end_date` menos la fecha de hoy. Negativo: venció y sigue `active` por el
   plazo de gracia; etiquétalo «vencida en gracia» y ponla primero en la prioridad.
4. **Prima en juego.** Suma de `premium` de las por renovar, **una suma por moneda** (`currency`;
   pesos colombianos si viene vacía). Nunca sumes monedas distintas ni las conviertas. Una póliza
   sin `premium` cuenta en las filas pero no en la suma: avísalo («3 sin prima informada»).
5. **Tasa de renovación.** Solo para periodos ya vencidos del todo (con el plazo de gracia
   cumplido): `renewed ÷ (renewed + active sin sucesora + expired + not_renewed)`. Excluye las
   canceladas y di la fórmula junto al número. En un periodo corriente o futuro no la calcules:
   muestra «renovadas hasta hoy» y «por renovar».
6. **Por vendedor.** Agrupa por `commission_sellers.sellers[].name` de la fila. Si `commission_sellers`
   es `null`, «sin vendedor». Una póliza con dos vendedores cuenta en cada uno en esa tabla; el
   total general no se duplica. Di que esa tabla puede sumar más que el total por ese motivo.
7. **Individual o colectiva.** Se lee `policy_type` en cada fila; no es un filtro. Una colectiva
   tiene certificados: el informe cuenta la póliza madre, no cada asegurado.
8. **Prioridad.** Orden: (1) vencidas en gracia, (2) vencen en 7 días o menos, (3) 8 a 30 días,
   (4) el resto. Dentro de cada tramo, mayor prima primero. Es un orden de trabajo, no un juicio
   de riesgo.
9. **Cartera.** `balance` por moneda, solo de las pólizas listadas. Una aseguradora sin pagos no
   prueba que no deba: «sin dato».

## Qué no hacer

- No pases `policy_type` ni vendedor como filtro de `search_policies`: no existen.
- No cuentes las filas `pre_renewal` como pólizas que vencen: son la renovación de otra.
- No des por perdida una `active` vencida en gracia: todavía puede llegar su renovación.
- No muestres el `unique_key` ni el `raw_data`.
