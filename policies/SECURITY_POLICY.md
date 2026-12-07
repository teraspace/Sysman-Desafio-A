# Política de seguridad

## Datos y secretos

- Todas las filas de laboratorio deben ser ficticias y generadas de forma reproducible.
- No guardes contraseñas, tokens, wallets ni connection strings con credenciales en Git, prompts, logs o reportes. Usa un almacén local de secretos aprobado y referencias a variables, nunca valores.
- Antes de enviar código a un proveedor de IA, confirma que el fragmento es público, que la licencia lo permite y que el proveedor/modelo está aprobado. Nunca envíes datos sensibles.
- Redacta hostname privado, usuario, contraseña y tokens en los logs.

## Ambientes y cuentas

- Mantén separados el contenedor Oracle de Discovery y la base/volumen de experimentación.
- Usa una cuenta administrativa solo para preparar el esquema y las cuentas.
- La cuenta Discovery tendrá lectura limitada a vistas de metadatos y código necesarias. No tendrá permisos de DML, DDL, `EXECUTE` sobre código de negocio ni acceso de lectura a datos de negocio que no sean necesarios.
- La cuenta de pruebas será distinta, limitada al esquema de fixtures y utilizable solo en un ambiente restaurable.
- No conectes SQLcl MCP a una base productiva ni uses `SYS` o `SYSTEM` para el trabajo del agente.

## SQLcl MCP

- Mantén el nivel más restrictivo disponible (`-R 4`) y habilita solo las herramientas necesarias.
- El nivel de restricción del servidor no reemplaza los grants de Oracle. `run-sql` puede enviar SQL; los privilegios efectivos de la cuenta deben ser la barrera para datos, DDL, DML y ejecución PL/SQL.
- Antes de habilitar el agente, inspecciona grants directos, roles habilitados, privilegios de sistema y de objeto. Registra evidencia de que no tiene DML, DDL ni `EXECUTE` de negocio.
- Prefiere vistas de metadatos estrechas preparadas por el administrador sobre grants amplios de catálogo. Si no es posible demostrar el límite, no conectes el agente.
- Los intentos negativos de permisos solo se hacen en un esquema/volumen desechable; no pruebes DDL o DML arriesgando la base que contiene evidencia.

## Operaciones con autorización

Requieren autorización antes de ejecutarse: instalar herramientas o dependencias; iniciar Colima/una VM; descargar una imagen Oracle; crear, borrar o restaurar volúmenes persistentes; y empezar el piloto Java. Informa antes el tamaño de descarga, espacio, RAM y CPU previstos.
