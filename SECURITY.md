# Política de seguridad

## Privacidad local y datos personales

Este repositorio es **local-first**. Los datos de clientes se tratan en la máquina del despacho. El airlock sustituye identificadores antes de cualquier otro proceso.

**Prohibición explícita:** no subas a incidencias, pull requests, debates, commits ni registros de Actions:

- facturas, tickets o PDF reales;
- NIF, NIE o CIF reales;
- IBAN o exportaciones bancarias;
- sales locales, credenciales o directorios de workspace de clientes.

Si un dato real aparece en un canal público, se trata como incidente de seguridad.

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
- Las rutas de cliente no pueden escapar del directorio del cliente activo (`workspace/clients/<alias>/` o el hash legado).
- La sal local nunca se confirma ni se escribe en los registros de auditoría.
- La sal se guarda en el keyring del sistema cuando está disponible. El fichero `~/.openprocedures/salt` con modo 600 solo se usa si el keyring no está disponible.
- Los registros de auditoría omiten identificadores en claro.
- Las pull requests desde forks se ejecutan con permisos mínimos de workflow y no usan `pull_request_target` para ejecutar código no confiable.

## Falso positivo CodeQL sobre SHA-256 de la sal

La consulta `py/weak-sensitive-data-hashing` permanece activa. No se desactiva ni se rebaja.

CodeQL modela `keyring.get_password` como origen de contraseña. Si ese valor entra en SHA-256, la consulta avisa porque un hash de contraseña debería ser computacionalmente costoso (Argon2, bcrypt, scrypt o PBKDF2). En el análisis local de esta rama, los dos avisos aparecen en `airlock/counterparty.py` y `airlock/sanitizer.py`.

En este repositorio la sal local no es una contraseña de autenticación. Es un pepper para tokens deterministas y para `sha256(sal + NIF normalizado)`, exigido por la especificación. Cambiar a un KDF rompería la continuidad entre trimestres y el formato documentado. El aviso debe tratarse como falso positivo documentado, no copiando la sal del keyring a un fichero ni desactivando la consulta.

La consulta no admite un modelo de barrera de datos para este caso. Un mantenedor con permiso de escritura puede descartar esas dos alertas como falso positivo en GitHub, con esta justificación. Hasta entonces el check CodeQL puede fallar aunque `scaffold` esté en verde.

## Ajustes de seguridad del repositorio

En este repositorio público están habilitados: análisis de secretos, protección de envío del análisis de secretos, alertas y actualizaciones de seguridad de Dependabot, informes privados de vulnerabilidades y debates (Discussions). Los tokens de workflow son de solo lectura por defecto. Las ejecuciones de workflow de contribuidores externos primerizos requieren aprobación.

`main` exige pull requests, CI en verde y conversaciones resueltas. Esas reglas se aplican a los administradores. Los force push y el borrado de `main` están bloqueados.

Este fichero documenta esos ajustes. No los cambia.

## Fuera de alcance de los informes públicos

- Peticiones para añadir presentación de trámites
- Peticiones para confirmar una sal real o un workspace real de cliente
- Hallazgos que dependen solo de reglas fiscales aún marcadas `unverified`, salvo que también rompan un control de seguridad

## Después de un informe

Los mantenedores acusan recibo, reproducen el problema con datos sintéticos y corrigen el control de seguridad. Se añaden o refuerzan tests. No se debilitan checks para ocultar un fallo.
