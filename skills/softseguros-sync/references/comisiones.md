# Comisiones (lectura)

Este MCP lee el módulo de Comisiones de la agencia: extractos, comisiones cargadas, liquidaciones,
convenios y reglas. **Solo lee**; conciliar, liquidar y editar convenios se hace en la app. Las tools
solo aparecen para los roles que ven Comisiones (no para Operación).

Para responder con método, usa la skill `softseguros-sync-comisiones` (estados, filtros, cifras y cómo
diagnosticar una comisión). Si no está instalada, esta tabla basta para elegir la tool:

| Quiero | Tool |
| --- | --- |
| Extractos cargados y los que faltan por llegar | `list_statements` |
| Un extracto con sus comprobaciones y filas | `get_statement` |
| Totales, conteos por estado y listas de comisiones | `search_commissions` |
| El detalle y el cálculo de una comisión | `get_commission_line` |
| Liquidaciones a vendedores y qué bloquea un cierre | `get_settlements` |
| Vendedores, reglas, convenios y tolerancias | `get_commission_setup` |
| Comisión estimada y vendedores de un ciclo de póliza | `get_policy_commission` |
| Historial de cambios de comisiones | `list_commission_audit` |

Reglas mínimas: meses `YYYY-MM`; `page_size` hasta 50; no sumes monedas distintas; no recalcules lo
que devuelve la tool; documentos, contactos y datos bancarios nunca llegan.
