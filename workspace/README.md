# Workspace local de clientes

Este directorio guarda el trabajo local de cada cliente. Los datos reales no se versionan.

## Nombre del directorio

`workspace/clients/<alias>/`

El alias es opaco (`--client client_001`). El formato legado `sha256(identificador_normalizado + sal_local)` se conserva solo para el flujo de andamiaje. La sal no se confirma en git. La continuidad de la sal entre trimestres importa para agregar el Modelo 347.

## Contenido esperado por cliente

- `business_context.json`: perfil anonimizado de trabajo
- `drafts/`: borradores locales con sello de auditoría
- `audit_log.jsonl`: registro de eventos de ese cliente

## Aislamiento

El código rechaza cualquier lectura o escritura fuera del directorio del cliente activo, incluidos segmentos `..` y escapes por enlace simbólico.

No mezcle expedientes de clientes distintos en la misma carpeta.
