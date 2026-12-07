# Estimación y control de costo de IA

**Corte de tarifas consultadas:** 2026-12-07. Solo proyecta apoyo al análisis y un piloto pequeño de este fixture; no estima el ERP completo ni IA en producción.

## Consumo de esta evaluación

- No se hicieron llamadas directas a un API de modelo externo desde los scripts del laboratorio.
- El entorno de Codex no expuso aquí el total de tokens ni un costo facturable por esta sesión: **NOT VERIFIED**. No se registra como consumo cero.
- La fuente examinada mide 265 líneas y 9.510 caracteres PL/SQL, más metadatos/exportaciones. No se envió código Sysman; el fixture es público MIT y los datos son ficticios.

## Proyección de una iteración de análisis + piloto pequeño

Supuesto de trabajo: 1 extracción de regla, documentación, 1 borrador de conversión, generación/revisión de casos y hasta 3 iteraciones. Los tokens son **estimados**, no medidos; una muestra del tokenizador del proveedor debe sustituir esta proyección antes del piloto.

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
