# Estrategia reversible y autorización de producción

**Estado:** propuesta estratégica posterior al cierre experimental del Desafío A. No se implementó una aplicación Java, no se abrió PostgreSQL y no se modificó producción.

## Principios y estado experimental

**OBSERVADO:** la caracterización ocurrió en CHAR_BASELINE y CHAR_CANDIDATE, dentro de la instancia Oracle existente. Los scripts de restauración reconstruyen solo esos owners y conservan los objetos/runs del profiler. SRC_OWNER y DISCOVERY_CATALOG conservaron su huella. No se modificó FIXED_DATE.

**PROPUESTA:** transición por etapas manteniendo Oracle como persistencia inicial. Una sola ruta debe ser dueña de cada efecto de negocio. No ejecutar simultáneamente trigger y Java escribiendo la misma alerta, ni introducir doble escritura a motores.

## Etapas reversibles propuestas

1. **Requisito y contrato:** resolver y firmar con BA las decisiones funcionales del informe final; identificar API/consumidores reales mediante discovery autorizado. No se presume un contrato REST.
2. **Ensayo aislado:** toda conversión vive en un branch y un esquema/ambiente de prueba separado. Mantener Oracle como referencia; las pruebas deterministas comparan filas, errores, transacciones y eventos.
3. **Modo sombra sin escrituras:** calcular la salida candidata a partir de la misma entrada sin ejecutar efectos laterales. Guardar discrepancias sintéticas/autorizadas en evidencia local; jamás duplicar notificaciones o movimientos para comparar.
4. **Canary de un solo escritor:** solo después de los gates, habilitar el caso de uso para un segmento explícito mediante flag de enrutamiento. Desactivar la ruta anterior para esa misma operación según el runbook aprobado. Mantener observabilidad y detener el canary ante error, divergencia, violación de SLO o side effect duplicado.
5. **Reversión operativa:** flag a la ruta anterior, reconciliar transacciones en curso y verificar conteos/auditoría con el responsable operativo. Practicar el switchback en preproducción antes del canary. Restaurar DDL/versión de aplicación según release versionado.
6. **Certificación PostgreSQL posterior:** proyecto y aprobación aparte; secuencial respecto a Oracle cuando el host no permita coexistencia. La equivalencia Java sobre Oracle debe cerrarse primero. Esta etapa no forma parte del Desafío A.

La reversión de CHAR_* comprobada es restauración de laboratorio, no procedimiento de recuperación del ERP. En este fixture, la línea baseline vuelve a reproducir trigger INVALID y ORA-04098; por tanto, restaurar el baseline no constituye una ruta de continuidad funcional. En un sistema real solo se autorizará switchback cuando exista una ruta anterior operativa o un fallback temporal aprobado por negocio/operaciones.

## Compuertas para autorizar producción

El paso a producción requeriría aprobación explícita y registrada de dueño funcional/BA, DBA/datos, seguridad, operación y autoridad de cambio. La aprobación del Desafío A no sustituye esos permisos. Lista de no-go/go:

- Reglas, límites transaccionales, concurrencia, idempotencia, mensajes de error y resultado ante alertas resueltas confirmados por BA; toda discrepancia aceptada o corregida por requisito firmado.
- Inventario de consumidores, contratos y dependencias reales completado; ninguna API demostrativa presentada como contrato existente.
- Suite determinista completa, casos negativos, multi-row, concurrencia, reinicio/reintento, efectos autónomos y rollback; comparación Oracle-candidato reconciliada y revisada por humanos.
- Umbrales p50/p95/p99, throughput, error rate, recursos y carga máxima aprobados por responsables antes de medir; resultados dentro del SLO.
- Revisión de seguridad y privacidad: cuentas mínimas, manejo de secretos, datos permitidos, aprobaciones del proveedor/modelo y no envío de información restringida a IA.
- Cambio y operación ensayados en un ambiente representativo: backup/restore, observabilidad, alertas, dueño de incidentes, ventana, plan de comunicación, runbook de deploy/cancelación y rollback verificado.
- Feature flag/estrategia de un solo escritor probada; conciliación de pedidos, stock, logs y alertas sin duplicación ni pérdida.
- Presupuesto de IA separado y autorizado si se propone asistencia API; topes y alertas al 50%, 80% y 100% configurados por el dueño del presupuesto.
- Aprobación de CAB/gestión de cambios y dueño de producto para un release concreto, con evidencia adjunta y decisión go/no-go.

El cumplimiento técnico no resuelve decisiones funcionales. Si un gate falta, el paso queda pendiente; no se rebaja el criterio ni se simula aprobación.

## Alcance actual

Solo se cerraron instalación/captura, análisis, propuesta candidate, caracterización Oracle sintética, profiler, restauración y documentación. Java, PostgreSQL, shadowing, canary, cutover y producción permanecen como propuesta futura.
