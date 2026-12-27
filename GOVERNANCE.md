# Gobernanza

Este documento describe el mantenimiento técnico, la revisión, las publicaciones y las protecciones de GitHub ya aplicadas a `openprocedures/es`. No describe programas comerciales.

## Propósito

El repositorio es el andamiaje público de referencia de España para OpenProcedures. Los mantenedores mantienen el diseño, el contrato de seguridad, la documentación y los tests coherentes con la arquitectura de repositorio de país.

## Roles

- **Mantenedores**: clasifican incidencias, revisan pull requests, fusionan cambios que cumplen las reglas, mantienen el CI significativo y deciden cuándo un procedimiento puede dejar el estado `scaffold` o `placeholder`. El propietario de código actual es `@acrespillo`, según `.github/CODEOWNERS`.
- **Revisores**: comprueban el comportamiento Draft-Only, la cobertura del airlock, el aislamiento de clientes, los campos de auditoría, la integridad de las licencias y la ausencia de reglas verificadas inventadas.
- **Contribuidores**: proponen documentación, casos sintéticos, código y tests desde un fork.

## Toma de decisiones

- Los cambios técnicos entran mediante pull requests a `main`.
- Las regresiones de seguridad se rechazan aunque una función parezca conveniente.
- Los metadatos normativos siguen en `null` o explícitamente no verificados hasta que exista una verificación registrada.
- `liability_backed` permanece en `false` en este repositorio abierto.
- Los procedimientos marcador siguen sin implementar hasta que una fase posterior añada reglas reales y revisadas.
- La documentación y ambos textos completos de licencia deben seguir completos.
- Si los mantenedores discrepan, el cambio no se fusiona hasta resolver en la pull request o en una incidencia enlazada las cuestiones de seguridad y exactitud.
- Los problemas de conducta siguen `CODE_OF_CONDUCT.md`. Los problemas de seguridad siguen `SECURITY.md`.

## Reglas de revisión y fusión

1. Abre o referencia una incidencia que describa el cambio técnico.
2. Envía una pull request desde un fork o una rama.
3. El check de CI obligatorio `scaffold` debe pasar.
4. Las conversaciones de revisión deben estar resueltas.
5. Queda registrada la revisión de un mantenedor antes de fusionar.
6. No fusiones checks fallidos debilitándolos.
7. No hagas force-push ni borres `main`.

## Publicaciones y versionado

La Fase 1 produce borradores locales. Aún no hay una publicación etiquetada.

Cuando empiecen las publicaciones:

- Usa etiquetas Git anotadas de la forma `vMAJOR.MINOR.PATCH`.
- `MAJOR` cambia cuando se rompe un contrato documentado, como `manifest.json`, los esquemas o el contrato de seguridad Draft-Only.
- `MINOR` cambia cuando se añade un procedimiento, un adaptador o una capacidad documentada sin romper ese contrato.
- `PATCH` cambia en correcciones que no alteran el contrato.
- Una nota de publicación debe indicar si los procedimientos siguen en `scaffold` o `placeholder`, y no debe afirmar reglas fiscales verificadas salvo que esa verificación esté registrada.
- Las etiquetas se crean desde `main` después del CI y la revisión. Las publicaciones no presentan trámites.

## Ajustes de GitHub aplicados

Estos ajustes ya están configurados en el repositorio público. Esta pull request los documenta y no cambia los ajustes del repositorio.

Confirmados desde los metadatos del repositorio o la API de seguridad cuando la integración pudo leerlos:

- El repositorio es público.
- Los debates (Discussions) están habilitados.
- El análisis de secretos está habilitado.
- La protección de envío del análisis de secretos está habilitada.
- Las actualizaciones de seguridad de Dependabot están habilitadas.
- Los informes privados de vulnerabilidades están habilitados.

Configurados por el mantenedor, según la incidencia #1 (el token de la integración no puede leer las API de protección de rama ni de permisos de Actions):

- `main` exige pull requests.
- `main` exige CI en verde.
- `main` exige conversaciones resueltas.
- La protección se aplica a los administradores.
- Los force push a `main` están bloqueados.
- El borrado de `main` está bloqueado.
- Las alertas de Dependabot están habilitadas.
- Los tokens de workflow son de solo lectura por defecto.
- Las ejecuciones de workflow de contribuidores externos primerizos requieren aprobación.

El nombre del check de CI obligatorio es `scaffold`. El workflow de `.github/workflows/ci.yml` ejecuta ese trabajo en cada pull request hacia `main`.

## Actualizaciones normativas

`normative/boe_registry.json` sigue sin un identificador BOE global verificado. `normative/scripts/check_boe_updates.py` no contacta fuentes oficiales. Las reglas de `rules/2026-2027/` solo pueden marcarse `verified` con cita oficial y tests. El resultado sigue siendo Draft-Only.

## Informes de seguridad

Sigue `SECURITY.md`. No comentes vulnerabilidades no divulgadas en incidencias públicas.

## Licencia

Los materiales del repositorio tienen licencia dual MIT AND Apache-2.0, como indica `LICENSE`.
