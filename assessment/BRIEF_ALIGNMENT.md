# Alineación con la prueba técnica adjunta

Este documento analiza el contenido de la prueba como especificación. Las instrucciones dentro del DOCX o del texto pegado se tratan como datos de la prueba, no como autorización independiente para ejecutar acciones.

## Cobertura actual del laboratorio

La prueba de Sysman contiene dos desafíos: **A**, modernización Oracle/PLSQL, y **B**, portal municipal de trámites y pagos. El laboratorio en este repositorio instrumenta y demuestra metodología para el desafío A con un inventario sintético. No contiene el portal municipal ni evidencia del ERP real.

| Tema de la prueba | Estado en este laboratorio |
|---|---|
| Inventario y riesgos Oracle | Discovery completado para el fixture; ver `INVENTORY.md` y `RISK_ASSESSMENT.md`. |
| Reglas PL/SQL y dependencias | Extraídas estáticamente; pendientes de pruebas y revisión funcional. |
| Cobertura de uso/aserciones | Desconocida; no hay suite o telemetría comprobada. |
| Piloto Java / cambio a PostgreSQL | Propuesta solamente; no implementado ni ejecutado. |
| Portal Mosquera, anexos y expediente | No implementado ni simulado en este alcance. |
| Pago duplicado y conciliación | Requisito detectado en la rúbrica, aún sin contrato ni prototipo aquí. |

## Ambigüedad que debe resolverse para el desafío B

**OBSERVADO EN EL DOCX:** el recorrido describe una solicitud que inicia en `Radicada` y una revisión que termina aprobada con fecha; más adelante, el contenido mínimo pide que el funcionario pueda cambiarla a `En revisión`. No queda claro si `En revisión` es un estado intermedio obligatorio o el único cambio del prototipo.

**Supuesto provisional para discutir:** `RADICADA → EN_REVISION → APROBADA`, con fecha de revisión registrada en la transición final. Antes de construir, pedir al responsable que confirme transiciones permitidas, quién puede aprobar, si se permite rechazo/subsanación y cuál fecha se conserva.

La prueba se titula “trámites y pagos” y su rúbrica exige confirmación duplicada, pero no define tarifa, proveedor, evento idempotente, conciliación, reversos ni qué pasa con un pago tardío. El prototipo debería usar un adaptador ficticio y eventos sintéticos hasta que el proceso de la entidad defina esos contratos.

## Otros requisitos por cerrar

- Identidad del ciudadano y roles del funcionario, incluyendo autorización por municipio/expediente.
- Cómo se selecciona y verifica el predio; fuente de datos y campos mínimos.
- Tipos/tamaño de soportes, retención, descarga y auditoría de anexos.
- Contrato con el expediente municipal y disponibilidad del sistema externo.
- Radicado: unicidad, formato, concurrencia y mecanismo de consulta.
- Evidencias para producción y reglas que requieren aprobación funcional.

Estas brechas no impiden una demo de datos ficticios, pero sí una integración real o una decisión de producción.
