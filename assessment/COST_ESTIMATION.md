# Estimación y control de costo de IA

**Corte de tarifas consultadas:** 2026-12-07. Los importes son proyecciones de tokens API para planificación; no son consumo medido, factura ni autorización de gasto. No incluyen implementación del piloto Java/PostgreSQL ni IA en producción.

## Consumo de esta evaluación

- No se hicieron llamadas directas a un API de modelo externo desde los scripts del laboratorio.
- El entorno de Codex no expuso aquí el total de tokens ni un costo facturable por esta sesión: **NOT VERIFIED**. No se registra como consumo cero.
- La fuente examinada mide 265 líneas y 9.510 caracteres PL/SQL, más metadatos/exportaciones. No se envió código Sysman; el fixture es público MIT y los datos son ficticios.

## Unidad de referencia del fixture: análisis y propuesta candidate

Supuesto de trabajo: una extracción de regla, documentación, propuesta de corrección PL/SQL candidate y diseño/revisión de pruebas deterministas, hasta 3 iteraciones. No incluye conversión ni implementación Java/PostgreSQL. Los tokens son **estimados**, no medidos; se deben reemplazar con tokenización de muestra antes de autorizar gasto.

| Tramo | Modelo de referencia | Entrada estimada | Salida estimada | Tarifa pública por 1M tokens | Costo estimado |
|---|---|---:|---:|---:|---:|
| Clasificación y código rutinario | GPT-6.2 Sol, Standard | 40.000 | 13.000 | $2 entrada / $10 salida | $0,21 |
| Caso ambiguo/transaccional | GPT-6.2 Astra, Standard | 10.000 | 5.000 | $8 entrada / $40 salida | $0,28 |
| **Subtotal** | | **50.000** | **18.000** | | **$0,49** |
| Reserva de retrabajo (30%) | | | | | **$0,15** |
| **Proyección con reserva** | | | | | **$0,64** |

Fórmula: `(tokens_entrada × tarifa_entrada + tokens_salida × tarifa_salida) / 1.000.000`; redondeo a centavos. Tarifas tomadas de la [página oficial de precios de API](https://developers.openai.com/api/docs/pricing) consultada el 2026-12-07. El precio y la disponibilidad pueden cambiar; refrescarlos al aprobar un piloto.

## Controles propuestos

- **Supuesto de tope para demo:** USD 1,00 de API; no es presupuesto aprobado para un programa Sysman.
- Alertar en USD 0,50 (50%) y USD 0,80 (80%); detener generación no crítica al llegar a USD 1,00 (100%) y pedir nueva autorización antes de continuar.
- Etiquetar gasto por proyecto/tarea/modelo; registrar modelo/versión, fecha, tokens de entrada/salida, iteraciones, costo, responsable y resultado. Guardar identificadores de ejecución, no secretos ni código sensible.
- Usar modelo económico para clasificación; modelo de código para conversiones y pruebas; modelo avanzado solo ante ambigüedad/riesgo. Toda salida es hipótesis hasta revisión y pruebas deterministas.
- No ejecutar llamadas LLM desde producción; este piloto evalúa desarrollo asistido, no una función IA del ERP.
- Costos de infraestructura, horas humanas, proveedor de nube, API del portal municipal y procesamiento de pagos quedan fuera de esta estimación.

**Pendiente para el ERP real:** conteo de artefactos, tamaños de contexto, frecuencia de cambios, muestras tokenizadas autorizadas, modelo aprobado, tarifa vigente, retención del proveedor y límites del contrato.

## Escenarios empresariales de sensibilidad

**OBSERVADO:** el inventario del fixture contiene 33 objetos Oracle, 265 líneas PL/SQL y 9.510 caracteres exportados. Los caracteres no se convierten a tokens mediante una proporción fija. El corte se puede repetir desde assessment/exports/source.csv y assessment/VOLUMETRY.md.

**SUPUESTO DE PLANIFICACIÓN:** una unidad cubre hasta 265 líneas y los metadatos de los 33 objetos: análisis y clasificación, documentación de reglas, una propuesta de cambio, diseño de pruebas deterministas y hasta tres iteraciones. No incluye construir/desplegar Java, migrar a PostgreSQL, IA en producción, tiempo humano ni infraestructura. Por unidad se estiman 40.000 tokens de entrada y 13.000 de salida para GPT-6.2 Sol, más 10.000 de entrada y 5.000 de salida para GPT-6.2 Astra.

| Modelo propuesto | Tarea | Entrada por unidad | Salida por unidad | Tarifa API Standard por millón | Costo por unidad |
|---|---|---:|---:|---:|---:|
| GPT-6.2 Sol | Clasificación, resumen, documentación y código rutinario | 40.000 | 13.000 | USD 2 entrada / USD 10 salida | USD 0,21 |
| GPT-6.2 Astra | Ambigüedad funcional, transacciones y revisión de riesgo | 10.000 | 5.000 | USD 8 entrada / USD 40 salida | USD 0,28 |
| **Total** | | **50.000** | **18.000** | | **USD 0,49** |

La unidad se redondea hacia arriba: ceil(líneas PL/SQL / 265). Se agrega 30% de reserva de retrabajo. La fórmula es costo base = Sol_entrada × 2 / 1.000.000 + Sol_salida × 10 / 1.000.000 + Astra_entrada × 8 / 1.000.000 + Astra_salida × 40 / 1.000.000; presupuesto = costo base × 1,30.

Las tarifas son de API Standard, consultadas el 2026-12-07 en el [tarifario oficial de OpenAI API](https://developers.openai.com/api/docs/pricing), la ficha oficial de [GPT-6.2 Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) y la ficha de [GPT-6.2 Astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra). No se aplican caché, Batch ni recargos regionales. Sol se propone para tareas repetibles de código/análisis y Astra para ambigüedad y riesgo. Disponibilidad, modelo aprobado y tarifas se deben verificar de nuevo al autorizar gasto.

| Escenario hipotético | Líneas PL/SQL | Unidades | Sol: tokens entrada/salida | Astra: tokens entrada/salida | Base | Reserva 30% | Presupuesto |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tamaño observado del fixture | 265 | 1 | 40.000 / 13.000 | 10.000 / 5.000 | USD 0,49 | USD 0,15 | **USD 0,64** |
| Sensibilidad 10K LOC | 10.000 | 38 | 1,52M / 494K | 380K / 190K | USD 18,62 | USD 5,59 | **USD 24,21** |
| Sensibilidad 100K LOC | 100.000 | 378 | 15,12M / 4,914M | 3,78M / 1,89M | USD 185,22 | USD 55,57 | **USD 240,79** |
| Sensibilidad 500K LOC | 500.000 | 1.887 | 75,48M / 24,531M | 18,87M / 9,435M | USD 924,63 | USD 277,39 | **USD 1.202,02** |

Los tres tamaños grandes son escenarios, no un censo ni una proyección confirmada de Sysman. Extrapolar por líneas no refleja complejidad, SQL no PL/SQL, reutilización de contexto, documentación/índices, revisiones humanas ni objetos que no aparezcan en la exportación. La propuesta original y los tests fueron asistidos en Codex, pero esta sesión no expuso tokens API ni costo facturable: consumo real **NO VERIFICADO**, no cero. No se afirma que los modelos listados hayan generado la propuesta candidate.

Cada escenario requiere autorización de gasto. Al registrar gasto real se guardan modelo/versión, fecha, tokens de entrada y salida, tarea, iteraciones, costo y resultado. Alertas al 50%, 80% y 100% del tope aprobado; al 100% se detiene trabajo no crítico y se solicita aprobación para aumentar el límite. Impuestos, asientos/planes, herramientas, búsquedas, entrenamiento, hosting y personal no están incluidos.
