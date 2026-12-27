# Política de seguridad

## Alcance

Esta política cubre el repositorio público OpenProcedures España: el airlock local, el aislamiento de clientes, el rastro de auditoría, el flujo Draft-Only, la documentación, el CI y los ajustes de seguridad de GitHub aplicados al repositorio.

## Cómo informar de una vulnerabilidad

Informa de los problemas de seguridad en privado. No abras una incidencia, un debate ni una pull request públicos que incluyan detalles de explotación, datos reales de clientes, sales o credenciales.

Canal preferido: los informes privados de vulnerabilidades de `openprocedures/es` están habilitados. Usa [Informar de una vulnerabilidad](https://github.com/openprocedures/es/security/advisories/new).

Incluye:

- Una descripción del problema
- Los ficheros o el flujo afectados
- Pasos de reproducción sintéticos
- El impacto sobre el modo Draft-Only, el airlock, el aislamiento, el tratamiento de la sal o los registros de auditoría

No envíes datos reales de NIF, NIE, CIF, IBAN, nóminas o facturas.

## Comportamiento seguro esperado

- Ninguna herramienta presenta trámites ni llama a una administración pública.
- El airlock se ejecuta en local y no accede a la red.
- Las rutas de cliente no pueden escapar de `workspace/clients/<hash>/`.
- La sal local nunca se confirma ni se escribe en los registros de auditoría.
- Los registros de auditoría omiten identificadores en claro.
- Las pull requests desde forks se ejecutan con permisos mínimos de workflow y no usan `pull_request_target` para ejecutar código no confiable.

## Ajustes de seguridad del repositorio

En este repositorio público están habilitados: análisis de secretos, protección de envío del análisis de secretos, alertas y actualizaciones de seguridad de Dependabot, informes privados de vulnerabilidades y debates (Discussions). Los tokens de workflow son de solo lectura por defecto. Las ejecuciones de workflow de contribuidores externos primerizos requieren aprobación.

`main` exige pull requests, CI en verde y conversaciones resueltas. Esas reglas se aplican a los administradores. Los force push y el borrado de `main` están bloqueados.

Este fichero documenta esos ajustes. No los cambia.

## Fuera de alcance de los informes públicos

- Peticiones para añadir presentación de trámites
- Peticiones para confirmar una sal real o un workspace real de cliente
- Hallazgos que dependen solo de la falta de reglas fiscales verificadas en este andamiaje, salvo que también rompan un control de seguridad

## Después de un informe

Los mantenedores acusan recibo, reproducen el problema con datos sintéticos y corrigen el control de seguridad. Se añaden o refuerzan tests. No se debilitan checks para ocultar un fallo.
