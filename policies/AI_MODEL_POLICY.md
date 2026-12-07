# Política de modelos y uso de IA

## Selección

- Usa consultas SQL, compiladores, linters, análisis estático y pruebas deterministas antes que un LLM cuando den una respuesta verificable.
- Usa modelos económicos para clasificar y redactar resúmenes simples; modelos especializados en código para conversiones y generación de pruebas; reserva modelos avanzados para casos ambiguos o de alto riesgo.
- Registra proveedor, modelo/version, fecha, tarea, tamaño aproximado del contexto y resultado. No presentes una interpretación del modelo como hecho observado.

## Límites

- La IA puede proponer reglas o conversiones; no aprueba requisitos ni reemplaza al responsable funcional.
- No permitas al modelo cambiar el esquema, invocar paquetes de negocio o escribir datos.
- Las pruebas generadas se revisan y ejecutan sin depender del modelo.
- Usa solo código público del proyecto de referencia y datos ficticios. No incluyas secretos ni código Sysman no autorizado.
- Si el consumo real de tokens no se puede leer, marca los valores como estimados y explica el método.

## Evidencia

Conserva la regla/origen, prompt o instrucciones relevantes, respuesta propuesta, revisión humana, casos de prueba, discrepancias y resultado final sin registrar secretos.
