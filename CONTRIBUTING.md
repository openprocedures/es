# Cómo contribuir a OpenProcedures España

Este es un proyecto público de código abierto. Las contribuciones son bienvenidas cuando mantienen el repositorio de referencia de España preciso, local y seguro para la revisión profesional.

## Política de idioma

El inglés es el idioma principal de OpenProcedures. Cada repositorio de país usa el idioma local principal de ese país. Este repositorio está en español (castellano), salvo `README.md`, que está en inglés. No incluyas texto en catalán, ni en el contenido ni en los nombres de archivos, directorios o identificadores locales.

Se conservan la sintaxis de programación, los nombres estándar de archivos del proyecto, los identificadores compartidos de la API del núcleo, los campos de protocolo, los textos de las licencias y el nombre del check de CI `scaffold`.

## Cómo contribuir

1. Lee `AGENTS.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` y este fichero.
2. Abre o comenta una incidencia con los formularios de GitHub. No pegues datos reales de clientes.
3. Haz un fork de `openprocedures/es`.
4. Crea una rama en tu fork.
5. Haz el cambio, añade o refuerza tests y ejecuta `python3 -m pytest`.
6. Abre una pull request contra `main` en `openprocedures/es`.
7. Espera el check de CI obligatorio `scaffold` y la revisión de un mantenedor.

Los envíos directos a `main` no son la vía de contribución. Usa un fork y una pull request.

## Qué acepta este repositorio

- Correcciones de documentación que describan el andamiaje tal como se comporta.
- Casos de procedimiento sintéticos o anonimizados en `tests/cases/` o en la carpeta `examples/` de un procedimiento.
- Correcciones de patrones del airlock que mejoren la detección sin enviar datos fuera de la máquina.
- Tests que refuercen Draft-Only, aislamiento, auditoría o esquemas.
- Avisos de cambios de criterio de la AEAT u otra administración, con una fuente pública citada para verificación posterior.

## Qué no acepta este repositorio

- Datos reales de clientes, valores reales de NIF/NIE/CIF, IBAN, nóminas, facturas u otros datos personales o fiscales.
- La sal local, las claves del vault o los directorios de workspace de clientes.
- Tipos, umbrales, plazos, identificadores BOE o versiones normativas presentados como verificados salvo que un mantenedor haya registrado esa verificación.
- Código o documentación que presente trámites o llame a una administración pública.
- Tests o checks de CI debilitados.
- Páginas de documentación vacías.

Está prohibido compartir datos reales de clientes en una incidencia, pull request, debate, commit o registro de Actions. Los mantenedores retirarán el contenido y pueden restringir la cuenta.

## Cómo proponer un caso de procedimiento

1. Usa solo identificadores sintéticos.
2. Describe el caso límite en lenguaje llano.
3. Incluye el JSON de entrada anonimizado.
4. Si aún no se conoce la salida esperada, dilo. No inventes un resultado de cálculo.
5. Usa el formulario de caso de procedimiento o una pull request. No hace falta saber programar para un informe escrito.

## Contribuciones asistidas por IA

Puedes usar un asistente de programación con IA. Sigues siendo responsable de la contribución.

- Revisa cada fichero generado antes de abrir la pull request.
- No pegues datos reales de clientes, sales ni credenciales en un asistente.
- Sigue `AGENTS.md`: Draft-Only, airlock primero, aislamiento de clientes y rastros de auditoría.
- Indica en la pull request si un asistente escribió una parte sustancial del cambio.
- No presentes reglas legales o fiscales no verificadas como si estuvieran comprobadas.

## Revisión y fusión

- Los mantenedores revisan primero la seguridad: Draft-Only, airlock, aislamiento, tratamiento de la sal y campos de auditoría.
- Los cambios de procedimiento siguen marcados `scaffold` o `placeholder` hasta que existan reglas verificadas.
- La documentación debe seguir coherente con `manifest.json` y los ficheros de licencia.
- El check de CI obligatorio llamado `scaffold` debe pasar.
- Las conversaciones de revisión deben estar resueltas.
- Hace falta la revisión de un mantenedor antes de fusionar.
- Consulta `GOVERNANCE.md` para la toma de decisiones, los roles, las publicaciones y la protección de rama.

## Desarrollo

```bash
python3 -m pip install -r requirements.txt
python3 -m pytest
```

Sigue `AGENTS.md` mientras trabajas en este repositorio.

## Licencia de las contribuciones

Al enviar una contribución aceptas que pueda distribuirse bajo la licencia dual del repositorio, MIT AND Apache-2.0. Quien la reciba puede elegir cualquiera de las dos licencias; las contribuciones se aceptan para que quien las reciba conserve esa elección.
