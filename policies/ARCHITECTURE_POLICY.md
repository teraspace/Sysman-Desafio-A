# Política de arquitectura

## Estrategia

- Conserva Oracle como persistencia durante el primer desacoplamiento.
- Extrae reglas de negocio gradualmente a Java 17 y certifica equivalencia antes de cambiar el motor.
- Usa PostgreSQL como destino de certificación cuando el equipo y la memoria lo permitan; no ejecutes dos bases pesadas simultáneamente en el Mac de 8 GB.
- No conviertas PL/SQL a PL/pgSQL por defecto. Clasifica cada objeto en: A extraer a Java; B conservar y convertir a PostgreSQL; C reemplazar por SQL declarativo; D retirar con aprobación funcional; E investigar.

## Java

- Organiza el piloto en adaptadores de entrada REST, casos de uso, dominio, puertos y adaptadores de persistencia.
- El dominio no depende de Oracle, PostgreSQL, JDBC ni Hibernate.
- Usa JPA/Hibernate para operaciones convencionales y JDBC/SQL específico cuando la evidencia de rendimiento o semántica lo justifique.
- Verifica límites arquitectónicos con pruebas, por ejemplo ArchUnit, si la dependencia se aprueba.
- Spring Boot es una elección del laboratorio, no un hecho confirmado del ERP de Sysman.

## Contratos y transacciones

- Preserva los contratos existentes solo si se recuperan del sistema real. Para el proyecto de referencia, marca OpenAPI y ejemplos HTTP como ficticios de demostración.
- Documenta límites transaccionales, concurrencia, triggers y efectos laterales, incluido el registro autónomo, antes de mover lógica.
- Mantén APIs idempotentes cuando una repetición pueda duplicar una operación.

## Estructura propuesta

```text
AGENTS.md
policies/
missions/
lab/                 # scripts de creación, seed, privilegios y restauración
fixtures/            # datos sintéticos y manifiesto de la versión pública fijada
discovery/           # consultas deterministas y exportadores JSON/CSV
assessment/          # reportes humanos solicitados
evidence/             # logs, resultados estructurados y gráficos reproducibles
tests/                # aserciones Oracle y pruebas de aceptación
pilot/                # aplicación Java mínima y adaptadores de persistencia
api/                  # OpenAPI, colección Postman y fixtures HTTP
```

El checkout de referencia debe quedar fuera del contexto de herramientas del agente Discovery. El cargador de fixtures y el perfil Discovery deben tener rutas y permisos separados.
