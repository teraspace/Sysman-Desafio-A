# Sysman Oracle Modernization Assessment Lab

Este repositorio contiene un laboratorio reproducible para evaluar una modernización gradual de PL/SQL a Java y la portabilidad hacia PostgreSQL. No implementa una migración completa del ERP.

## Instrucciones generales

- Lee la política de seguridad y la misión activa antes de ejecutar herramientas.
- Registra cada afirmación relevante como **observada**, **inferida**, **supuesto** o **pendiente de validar**. Vincula los resultados con consultas, scripts, logs o archivos concretos.
- Usa exclusivamente datos ficticios. No uses credenciales reales ni envíes secretos o información sensible a servicios externos.
- No cambies sistemas legados ni bases productivas. Discovery y experimentación deben permanecer aislados.
- Durante Discovery no abras ni entregues al agente el checkout del código original. Su fuente primaria son los metadatos y el código recuperados de Oracle mediante herramientas autorizadas.
- La cuenta Discovery no puede modificar datos, ejecutar DDL ni invocar procedimientos de negocio. Verifica sus privilegios efectivos antes de conectarle un agente.
- Las pruebas deben poder ejecutarse sin LLM. Una sugerencia de IA es una hipótesis hasta que pase verificaciones deterministas.
- No instales dependencias, inicies la VM de Colima, descargues imágenes ni comiences el piloto hasta recibir aprobación explícita del plan y de sus requerimientos.
- No elimines volúmenes, snapshots, archivos de evidencia ni datos persistidos sin aprobación.

## Políticas

- `policies/SECURITY_POLICY.md`
- `policies/ARCHITECTURE_POLICY.md`
- `policies/QUALITY_POLICY.md`
- `policies/AI_MODEL_POLICY.md`
- `policies/AI_COST_POLICY.md`

## Misiones

Ejecuta una misión a la vez, en este orden y con sus criterios de aceptación:

1. `missions/DISCOVERY.md`
2. `missions/REVERSE_ENGINEERING.md` — incluye cobertura, clasificación y propuesta de piloto.
3. `missions/PILOT.md` — requiere aprobación específica del plan de piloto.
4. `missions/VALIDATION.md`

Una dependencia no disponible o una limitación del entorno debe quedar registrada; no se reemplaza con un resultado inventado.
