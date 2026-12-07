# Propuesta asistida por IA para LEGACY-001



**Fecha:** 2026-12-07

**Estado:** hipótesis probada en `CHAR_CANDIDATE`; revisión funcional y aprobación BA pendientes.



## Procedencia y límites



- La propuesta se generó en esta conversación con el asistente Codex. La versión exacta del modelo y los tokens usados no están expuestos por el cliente; no se inventan proveedor, versión ni costo.

- Entrada permitida: `assessment/exports/source.csv`, `errors.csv`, `dependencies.csv`, `columns.csv` y `constraints.csv`, recuperados de Oracle. No se consultó el checkout de referencia ni se enviaron datos o código a un servicio externo.

- La salida es una sugerencia técnica, no especificación de negocio. La suite SQL corre sin LLM.



## Instrucción usada



> Propón el cambio PL/SQL mínimo para eliminar `PLS-00405` en el compound trigger exportado `TRG_STOCK_ALERT_CHECK`. Conserva el evento, comparación `<=`, colección de filas, deduplicación, pronóstico, momento AFTER STATEMENT y límites transaccionales. No alteres otros objetos. Devuelve el diff y las decisiones funcionales que no puedas inferir.



## Cambio propuesto



Dentro de `TRG_STOCK_ALERT_CHECK`, se declara `v_reorder_min NUMBER` en la sección compartida del trigger y en `AFTER EACH ROW` se reemplaza la subconsulta en la condición por:



```sql

SELECT reorder_min INTO v_reorder_min

FROM products WHERE product_id = :NEW.product_id;

IF :NEW.qty_on_hand <= v_reorder_min THEN

```



El generador [`../lab/characterization/build_characterization.py`](../lab/characterization/build_characterization.py) aplica este cambio únicamente al DDL de candidate derivado de exports. El baseline mantiene la fuente original.



## Verificación técnica



- `CHAR_BASELINE`: trigger `INVALID`, `PLS-00405`; `PLACE_ORDER` termina en `ORA-04098` y revierte stock y orden (`evidence/char_baseline_legacy_001_test.log`).

- `CHAR_CANDIDATE`: trigger `VALID`, cero diagnósticos (`evidence/char_candidate_compile_test.log`).

- Candidate pasó 19/19 aserciones en `evidence/char_candidate_suite.log`, con profiler run 3.



La ejecución confirma compilación y los resultados sintéticos descritos; no demuestra intención de negocio, concurrencia ni aprobación humana. Revisar el `SELECT INTO` por fila, `NO_DATA_FOUND`, duplicados concurrentes y reglas de alertas antes de considerar un piloto.
