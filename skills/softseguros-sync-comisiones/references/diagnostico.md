# Diagnosticar una comisión

Se usa con [SKILL.md](../SKILL.md): aplican sus reglas de solo lectura y de datos ocultos.

## Contenido

1. Reunir lo mínimo
2. Encontrar la comisión
3. Leer el detalle
4. Según el caso
5. Entregar

## 1. Reunir lo mínimo

Al menos uno: número de póliza, código del extracto (p. ej. `SUR-202608-Q2`), vendedor, o
mes y aseguradora.

## 2. Encontrar la comisión

1. Con número de póliza: `search_commissions` con `q` para ver en qué estados aparece (`counts`), y
   luego con el `status` que tenga resultados.
2. Con código de extracto: `list_statements` con `q`, y después `get_statement` o
   `search_commissions` con `statement_id`.
3. Si no aparece en ningún estado:
   - ¿El extracto está cargado? `list_statements` (`include_expected=true` muestra los que faltan).
   - ¿El extracto tiene comprobaciones fallidas o diferencias (`money_status`)?
   - ¿El número está escrito distinto en el extracto? Busca por una parte de él.

Si hay varias filas para la misma póliza (varios extractos, recibos o reversos), muéstralas y di
cuál estás analizando.

## 3. Leer el detalle

`get_commission_line`. Mira, en este orden:

| Campo | Responde |
| --- | --- |
| `status`, `processing` | Dónde está y si el procesamiento falló (`error_code`) |
| `reconcile.reason`, `candidates`, `suggestion`, `duplicate_of` | Qué la detiene |
| `classification.why`, `method` | Cómo la clasificó el procesador |
| `amount`, `premium`, `received_pct`, `agreement_pct`, `rate_flag` | Lo pagado contra lo pactado |
| `policy`, `policy_detail` | Qué póliza y qué vigencia tomó |
| `sellers` | Porcentaje, base y monto de cada vendedor |
| `hold`, `discarded`, `settlement_draft`, `liquidation` | Si está retenida, descartada o en un corte |
| `read`, `repairs`, `source_ref` | Qué decía el archivo y qué se corrigió al leerlo |
| `history` | Qué se le hizo antes |

`classification.why` ya explica el caso en palabras: cítalo y amplíalo, no lo reemplaces con una
teoría propia.

## 4. Según el caso

| Caso | Qué comprobar | Qué hacer en la app |
| --- | --- | --- |
| `policy_not_found` | `read.policy_number` contra `candidates` y `suggestion` | «Vincular póliza» o «Aceptar sugerencia». Si la póliza no está en el Sincronizador, hay que cargarla primero |
| `possible_duplicate` | La otra fila (`duplicate_of`): extracto, recibo, monto | «Es otra» si son pagos distintos; «Descartar» si se repite |
| `no_agreement_line` | `get_commission_setup` `section=agreements` con `carrier_slug`: versión vigente en el mes del extracto y línea del producto | Un Administrador agrega la línea o el código al convenio |
| `no_seller` | `get_policy_commission` y `section=sellers` | Asignar vendedor a la póliza |
| `pending` con error | `processing.error_code` | Si no cambia al rato, avisar al equipo de Softseguros con el código y la hora |
| `held` | `hold`: retenida a mano, o comisión positiva de una póliza cancelada o no renovada | «Liberar», si se confirma que se paga |
| `under_rate` | `received_pct` contra `agreement_pct`, y `section=settings` (`tolerance_pct_points`, `tolerance_amount`) | Reclamar a la aseguradora, o corregir el convenio si está mal |
| Sobrecomisión | `classification.overcommission_amount` y el % del convenio | Normalmente nada: los vendedores se calculan sobre la comisión sin la sobrecomisión |
| `out_of_period` | `read.paid_on` está fuera del periodo del extracto | Informativo; confirmar que no se haya pagado ya en otro extracto |
| Reverso | `reversal_of` y la fila original | Revisar que el reverso descuente lo que se había pagado |
| `ready` sin liquidar | `settlement_draft`, `liquidation` y `get_settlements` con el id del corte abierto (`review.blockers`, `warnings`) | Resolver los bloqueos y cerrar el corte |

Otras marcas (`no_agreement`, `additional_without_base`, `product_code_mismatch`): usa el `why` de
la comisión.

**El vendedor recibe otro monto:** compara `sellers[]` de la comisión (`pct`, `base`,
`fixed_amount`) con `get_policy_commission` y `section=rules`. La regla se aplica según el mes.

**Alguien lo cambió:** `list_commission_audit` con `entity_type` (`commission_line`,
`policy_sellers`, `agreement`, `rule`, `default_rule`, `statement`, `settlement`,
`commission_settings`) y `entity_id` si lo tienes. El actor llega como identificador de usuario.
Las filas de liquidaciones (`settlement`, `settlement_adjustment`, `settlement_settings`,
`seller_reassignment`) solo las ve quien puede liquidar: a un rol Consulta no le salen, y pedirlas
por `entity_type` se rechaza. Dilo así, sin concluir que nadie cambió nada.

## 5. Entregar

```
Comisión: póliza <número> · extracto <código> · <monto y moneda> · estado <en palabras>

Causa: <una o dos frases>

Evidencia:
- <dato de la herramienta, en palabras>
- …

Qué hacer: <pasos en la aplicación> · lo puede hacer <rol de la agencia>

Sin comprobar: <lo que el MCP no muestra o no pudiste verificar; omitir si no hay>
```

- Escribe los estados como se ven en la app («Por conciliar»), no sus claves internas.
- No muestres `unique_key`, identificadores internos ni el JSON, salvo que los pidan para escalar.
- Si la evidencia no alcanza para una causa, dilo y di qué falta. No completes con suposiciones.
- Si piden un mensaje (para la aseguradora o un vendedor), redáctalo como borrador para que lo envíe la persona, sin
  detalles internos.
