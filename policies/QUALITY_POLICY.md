# Política de calidad

- Cada script de preparación declara entradas, efectos, permisos y procedimiento de restauración.
- Fija versiones de herramienta e imagen; registra digest de imagen y commit de código cuando se descarguen.
- Produce JSON/CSV legibles por máquina y reportes Markdown legibles por el equipo.
- Distingue conteos exactos de estadísticas Oracle estimadas. No ejecutes `COUNT(*)` indiscriminado en tablas grandes.
- Cada regla identificada enlaza a objeto, líneas de `USER_SOURCE`/vista autorizada y evidencia de prueba o marca explícitamente la ausencia de ella.
- Verifica resultados con SQL, compilación, pruebas de caracterización y comparaciones reproducibles. Las pruebas no dependen de un LLM.
- Restaura la base a un estado conocido antes de cada escenario que cambie datos.
- No marques un objeto como obsoleto solo por no aparecer en una ejecución.
- Un piloto solo se considera aceptado cuando pasan pruebas funcionales, de límites, errores, efectos laterales y equivalencia; la salida de Oracle y Java queda comparada automáticamente.
- Conserva limitaciones, incertidumbres y fallos en el reporte. No simules aprobación de Business Analyst ni responsable funcional.
