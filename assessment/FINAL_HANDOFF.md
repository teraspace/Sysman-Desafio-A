# Cierre experimental del Desafío A e índice de sustentación

**Corte:** 2026-12-07. **Estado:** implementación experimental de caracterización terminada. Los términos OBSERVADO, INFERIDO, PROPUESTA y PENDIENTE DE VALIDAR separan hechos del laboratorio de decisiones futuras.

## Resumen ejecutivo

| Tema | Resultado |
|---|---|
| LEGACY-001 | La exportación Oracle contiene el error estático PLS-00405; la instalación inicial registrada en EXECUTION_LOG.md falló con ORA-04098. CHAR_BASELINE reprodujo el fallo. |
| Corrección candidate | El cambio mínimo compiló en CHAR_CANDIDATE y pasó 19/19 aserciones de suite sintéticas. No fue aplicado a SRC_OWNER ni aprobado por BA. |
| Aislamiento | Las huellas de SRC_OWNER y DISCOVERY_CATALOG coincidieron antes/después; no hubo referencias/grants cruzados ni cambios a FIXED_DATE. |
| Seed/restauración | Los dos owners terminaron con seed v2 completa y conteos verificados; profiler preservado. |
| Cobertura | DBMS_PROFILER: baseline 11/69 líneas válidas (15,94%), candidate 84/87 (96,55%). Es cobertura de líneas, no de ramas ni rendimiento. |
| Piloto | Stock bajo → alerta → pronóstico se seleccionó por representatividad estructural. Representatividad estadística del ERP no demostrada. |
| Estrategia | Se propone transición reversible por etapas y compuertas. No se autorizó un cambio productivo. |
| IA | Tarifas oficiales consultadas al 2026-12-07; sensibilidad 10K/100K/500K LOC presupuestada. Tokens/costo reales de esta asistencia no verificados. |
| Fuera de alcance | No se implementó Java, no se inició ni consultó PostgreSQL de laboratorio, y no se amplió el laboratorio. |

## Resultados experimentales

**OBSERVADO:** baseline reprodujo PLS-00405/ORA-04098 y rollback de pedido/stock. Candidate quedó VALID con 19/19 aserciones; las ocho tablas sintéticas pasaron conteos. DBMS_PROFILER se ejecutó en la misma instancia existente. La restore final dejó baseline en estado esperado inválido, candidate válido y runs guardados.

**OBSERVADO:** candidate y RUN_REORDER_SCAN discrepan para LAB-MULTI: trigger con forecast 0, scan con piso 5; el scan añade alerta repetida aunque ya haya una abierta. C-06 además observa alerta nueva con historial previo resuelto. Estos son comportamientos del fixture, no políticas confirmadas.

**OBSERVADO:** memoria Oracle alcanzó 2,435 de 2,5 GiB (97,4%). No se midieron latencias, throughput ni cargas concurrentes. Un PostgreSQL Homebrew del host ya estaba activo antes y no fue iniciado, detenido ni consultado por esta tarea.

## Propuestas estratégicas

- **PROPUESTA:** mantener stock bajo → alerta → forecast como futuro piloto, por integrar DML, trigger, paquete, tres tablas y frontera transaccional en una unidad pequeña. No es muestra estadística de Sysman.
- **PROPUESTA:** usar GPT-6.2 Sol y GPT-6.2 Astra bajo API Standard, presupuesto derivado del inventario, reserva de retrabajo y topes autorizados. Tarifas y escenarios no son consumo medido.
- **PROPUESTA:** Oracle primero, modo sombra sin efectos, un solo escritor en canary, rollback ensayado y certificación PostgreSQL en etapa separada.
- **PENDIENTE:** aprobación funcional y gates de producción. Ver TRANSITION_STRATEGY.md y COST_ESTIMATION.md.

## Preguntas funcionales pendientes

1. ¿Se alerta ante cada actualización que deja stock bajo o solo al cruzar el mínimo?
2. ¿Se crea una nueva alerta si el historial tiene una alerta resuelta?
3. ¿Cuál es la clave única y la política de concurrencia/idempotencia?
4. ¿Trigger y RUN_REORDER_SCAN deben deduplicar igual y aplicar el mismo mínimo de sugerido?
5. ¿Cuáles son pesos, días, lookback, lead time y fallback autorizados del pronóstico?
6. ¿Quién posee commit/rollback y cómo se preservan auditoría y efectos autónomos ante falla parcial?

No se registra aquí aprobación de BA.

## Índice de entregables y evidencia

| Entregable o evidencia | Contenido que sustenta | Estado |
|---|---|---|
| README.md | Estado general, límites y navegación | Actualizado al cierre |
| INVENTORY.md, VOLUMETRY.md, DEPENDENCIES.md | Procedencia Oracle, inventario, tamaño y grafo | Exportaciones de fixture |
| LEGACY_DEFECTS.md | Registro LEGACY-001, impacto, dependencias y alternativas | Estático separado de runtime |
| exports/source.csv, errors.csv, dependencies.csv | Código/errores/dependencias devueltos desde Oracle | Evidencia estática |
| EXECUTION_LOG.md | Fallo de instalación inicial ORA-04098 en Discovery | Evidencia histórica runtime, separada del análisis estático |
| evidence/char_baseline_legacy_001_test.log | Reproducción aislada baseline y rollback | Runtime sintético |
| AI_PROPOSAL_LEGACY-001.md, evidence/char_candidate_compile_test.log | Cambio mínimo propuesto y compilación candidate | Hipótesis técnica probada |
| evidence/char_candidate_suite.log | Suite candidate | 19/19 aserciones de suite |
| evidence/assertion_matrix.csv | Resultado individual por aserción | 42 filas |
| evidence/business_rule_coverage.csv | Cobertura de reglas BR-001..BR-009 | 9 reglas |
| COVERAGE_REPORT.md, evidence/coverage_matrix.csv | Métrica por artefacto y denominador | 10 artefactos |
| evidence/profiler_raw*.txt y profiler_line_details.csv | Datos sin procesar y contadores DBMS_PROFILER | Runs baseline 1–2/candidate 1–3 |
| evidence/isolation_before.txt, isolation_after_provision.txt, isolation_after_tests.txt, isolation_after_restore.txt | Huellas de fuente/catalog antes y después | SHA-256 coincidente |
| evidence/isolation_check_after_restore.txt, evidence/final_verification.txt | Privilegios y referencias cruzadas al cierre | Cero cruces; FIXED_DATE NULL |
| CHARACTERIZATION_PLAN.md, lab/characterization/seed_v2.sql | Seed completa y controles temporales | Solo datos sintéticos |
| lab/characterization/generated/restore_baseline.sql y restore_candidate.sql | Restauración protegida por owner | Ejecutada y verificada |
| evidence/char_baseline_restore_seed_parser_failure.log | Fallo del primer parser del harness | Preservado y corregido; no es defecto de aplicación |
| PILOT_PROPOSAL.md, MIGRATION_RECOMMENDATIONS.md, RISK_ASSESSMENT.md | Selección, clasificación y riesgos | Propuestas separadas de experimentos |
| COST_ESTIMATION.md | Tokens, modelos, tarifario y sensibilidad empresarial | Estimación, no consumo real |
| TRANSITION_STRATEGY.md | Reversión y gates de producción | Propuesta; no ejecutada |
| VALIDATION_REPORT.md, EXECUTION_LOG.md | Límites, decisiones y cronología | Cierre del Desafío A |

Los nombres de informes, exports y evidence sin prefijo son relativos al directorio assessment/; README.md y las rutas lab/ parten de la raíz del repositorio. Los CSV/JSON de exports proceden de Oracle; los logs corresponden a las ejecuciones enumeradas. La seed v2, las filas de prueba y los resultados candidate son sintéticos.

## Estado final y siguiente autorización

El laboratorio experimental queda cerrado y restaurado. No iniciar piloto Java ni PostgreSQL hasta una solicitud y aprobación específicas, luego de resolver las decisiones de BA, definir SLOs, completar seguridad/operación y demostrar rollback en ambiente representativo. La autorización actual no cubre producción.
