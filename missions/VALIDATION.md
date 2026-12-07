# Misión de validación de sugerencias de IA

## Objetivo

Verificar una conversión propuesta por IA contra el comportamiento observado de una regla PL/SQL y documentar discrepancias y correcciones.

## Herramientas autorizadas

- Regla/código recuperados vía Discovery, modelo de código aprobado y pruebas locales deterministas.
- Oracle y Java en entornos aislados; PostgreSQL solo si el escenario está aprobado y cabe en recursos.

## Restricciones

- Las pruebas deben ejecutarse sin LLM.
- No cambiar resultados esperados para hacer pasar una conversión.
- Si se introduce un error a propósito, etiquetarlo como defecto experimental, nunca como fallo espontáneo del modelo.
- No ejecutar conversión en producción ni invocar procedimientos de negocio desde el agente Discovery.

## Entradas

- Regla y código fuente con referencias, criterios de aceptación, datos ficticios y estado inicial restaurable.

## Salidas

- `assessment/VALIDATION_REPORT.md` con código original, interpretación, propuesta de IA, casos esperados, resultados, diferencias, correcciones y conclusión.
- Pruebas reproducibles para casos normales, límites, excepciones y efectos sobre datos.

## Criterios de aceptación

- Cada comparación es repetible y pasa contra una base restaurada.
- Las salidas y efectos de Oracle y conversión se comparan mediante aserciones.
- Las discrepancias tienen causa y corrección documentadas; no hay aprobaciones humanas simuladas.
- El informe separa hechos medidos, inferencias y limitaciones.
