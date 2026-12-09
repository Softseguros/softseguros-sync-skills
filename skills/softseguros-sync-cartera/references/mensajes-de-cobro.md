# Borradores de mensajes de cobro

Son borradores para que la persona los revise y los envíe. Este MCP no envía mensajes ni tiene
datos de contacto: usa marcadores donde falte un dato, y nunca inventes uno.

## Contenido

- [Reglas](#reglas)
- [Por vencer](#por-vencer)
- [1 a 30 días](#1-a-30-días)
- [31 a 90 días](#31-a-90-días)
- [Más de 90 días](#más-de-90-días)
- [Con acuerdo de pago o débito automático](#con-acuerdo-de-pago-o-débito-automático)

## Reglas

- Tono respetuoso y directo. Sin amenazas ni lenguaje de abogado.
- Datos que sí puedes poner: nombre del pagador, aseguradora, producto, número de póliza, cuota
  N de M, vencimiento, saldo con su moneda y días de mora.
- Marcadores obligatorios: `[NOMBRE DE LA AGENCIA]`, `[CANAL DE PAGO]`, `[TELÉFONO DE CONTACTO]`.
- Nada de recargos, intereses, ni «su póliza será cancelada el día X»: no están en el MCP y cada
  aseguradora tiene su regla. Si la persona quiere mencionar el riesgo de cancelación, que ella
  ponga el plazo.
- Si hay varias cuotas, un solo mensaje con una lista corta, no un mensaje por cuota.
- Un mensaje por cliente, redactado para WhatsApp o correo (pregunta cuál).

## Por vencer

> Hola [NOMBRE]. Le recordamos que el [FECHA] vence la cuota [N] de [M] de su póliza [NÚMERO] de
> [ASEGURADORA] por [SALDO]. Puede pagar por [CANAL DE PAGO]. Cualquier duda, escríbanos al
> [TELÉFONO DE CONTACTO]. [NOMBRE DE LA AGENCIA]

## 1 a 30 días

> Hola [NOMBRE]. Revisando su póliza [NÚMERO] de [ASEGURADORA], vemos pendiente la cuota [N] de
> [M], vencida el [FECHA], por [SALDO]. Si ya la pagó, avísenos para verificarlo. Si no, puede
> pagarla por [CANAL DE PAGO]. [NOMBRE DE LA AGENCIA]

## 31 a 90 días

> Hola [NOMBRE]. Tiene [CANTIDAD] cuotas pendientes de su póliza [NÚMERO] de [ASEGURADORA], por un
> total de [SALDO], la más antigua con [DÍAS] días de vencida. Queremos ayudarle a ponerse al día:
> ¿le sirve que hablemos esta semana para revisar opciones? Escríbanos al [TELÉFONO DE CONTACTO].
> [NOMBRE DE LA AGENCIA]

## Más de 90 días

Antes de redactar, pregunta a la persona si ya habló con el cliente. Si no lo ha hecho, propón una
llamada primero y deja el mensaje como seguimiento:

> Hola [NOMBRE]. Le escribimos por la póliza [NÚMERO] de [ASEGURADORA], con saldo pendiente de
> [SALDO] y [DÍAS] días de mora. Necesitamos acordar con usted cómo regularizarlo. ¿Cuándo
> podemos hablar? [NOMBRE DE LA AGENCIA]

## Con acuerdo de pago o débito automático

- `has_payment_agreement`: no pidas el pago como si no hubiera acuerdo. «Vemos un acuerdo de pago
  vigente; ¿podemos confirmar el estado de la cuota [N]?».
- `has_automatic_debit`: pregunta antes de cobrar. «Su póliza tiene débito automático y la cuota
  [N] aparece pendiente; ¿podría verificar que su cuenta tenga fondos o que el débito siga
  activo?».
