# Misión de ingeniería inversa

## Objetivo

Documentar reglas, entradas/salidas, precondiciones, validaciones, errores, efectos sobre datos, transacciones y casos límite desde código PL/SQL recuperado de Oracle. Revisar las pruebas existentes, clasificar destinos arquitectónicos y proponer un piloto sin implementarlo.

## Herramientas autorizadas

- Resultados del Discovery y fragmentos recuperados mediante SQLcl MCP con cuenta de solo lectura.
- Análisis estático y modelo de IA aprobado para sintetizar candidatos de reglas.
- Validador local para comprobar que cada cita apunta a un objeto y línea existentes.

## Restricciones

- No consultar el checkout original desde el agente. No ejecutar procedimientos para inferir comportamiento.
- No aceptar código legado como especificación correcta por defecto.
- No presentar inferencias como reglas aprobadas ni simular revisión humana.
- No enviar código o datos sensibles a servicios externos.

## Entradas

- Inventario, código fuente PL/SQL recuperado desde Oracle, dependencias y evidencia de pruebas.

## Salidas

- `assessment/BUSINESS_RULES.md` con IDs estables y referencias a objeto/líneas.
- `assessment/COVERAGE_REPORT.md` separando objetos inventariados, ejecutados, cubiertos por aserciones, no observados y de uso desconocido.
- `assessment/MIGRATION_RECOMMENDATIONS.md` clasificando cada componente A/B/C/D/E con evidencia y riesgos.
- `assessment/PILOT_PROPOSAL.md` con alcance, mediciones, riesgos, prueba de reversión y recursos requeridos.
- `assessment/COST_ESTIMATION.md` con tokens y tarifas estimados o medidos, supuestos, topes y manejo de desvíos.
- Lista de preguntas para Business Analyst y responsable funcional.
- Clasificación de cada hallazgo: observado, inferido, requisito pendiente o posible defecto legado.

## Criterios de aceptación

- Cada regla tiene identificador único, evidencia de origen, condiciones y efecto.
- Cada componente clasificado tiene criterios y evidencia; D requiere aprobación funcional y objetos no observados no se marcan obsoletos.
- El piloto propuesto tiene criterios medibles y aún no ha sido implementado ni ejecutado.
- Se separan comportamientos observados de interpretación y requisitos no confirmados.
- Las reglas sin prueba o con cobertura desconocida se etiquetan explícitamente.
- El documento pasa el validador de referencias y revisión humana queda pendiente hasta que ocurra.
