# AGENTS.md — OpenProcedures España

## 1. Primera directiva: Draft-Only

Todas las operaciones de este repositorio se limitan a leer, validar y generar borradores locales, ficheros de importación e informes de apoyo para revisión humana.

Este repositorio no tiene capacidad técnica para presentar declaraciones, altas censales, trámites laborales ni ninguna otra acción irreversible ante la AEAT, la TGSS, el Registro Mercantil, DEHú u otra administración pública. La presentación electrónica, el certificado digital y la presentación oficial corresponden exclusivamente al profesional habilitado.

Si una acción pedida presentaría, firmaría, pagaría, notificaría o modificaría un registro oficial, detente y devuelve un rechazo estructurado. No inventes una vía de presentación.

## 2. Airlock primero

Nunca leas ficheros reales de clientes del sistema de ficheros del despacho hacia el contexto de un modelo.

Toda ingestión de facturas, libros, nóminas, exportaciones de ERP y texto libre debe pasar por el airlock local (`airlock/sanitizer.py`, patrones en `airlock/patterns_es.yaml`) antes de que cualquier contenido llegue a un modelo de lenguaje o salga de la máquina.

- El airlock se ejecuta en local y no accede a la red.
- Los identificadores fiscales (NIF, NIE, CIF), IBAN españoles, correos, teléfonos y otros patrones configurados de datos personales se sustituyen por tokens referenciales.
- La sal local nunca se confirma en git, nunca se registra y nunca se coloca en borradores, auditoría ni contexto de un modelo.

## 3. Aislamiento de clientes

Los espacios de trabajo de clientes viven solo en `workspace/clients/<sha256_nif>/`, donde el nombre del directorio es `sha256(normalized_identifier + local_salt)`. NIE y CIF siguen el mismo esquema cuando identifican al cliente.

- La única zona escribible de cliente es el directorio del cliente activo.
- Rechaza lecturas y escrituras que escapen de ese directorio, incluidos segmentos `..` y escapes por enlace simbólico.
- No abras el espacio de trabajo de otro cliente en la misma sesión.
- Los datos de cliente de `workspace/` son locales y están ignorados por git.

## 4. Frescura normativa

Antes de cualquier trabajo de procedimiento, lee `manifest.json` y el `rules.yaml` del procedimiento.

Detente y emite un aviso estructurado cuando ocurra cualquiera de estas condiciones:

- `normative_status.last_verified_boe_id`, `normative_version`, `effective_from` o `effective_to` es `null` o está marcado como no verificado.
- La fecha de la operación queda fuera de una ventana de validez verificada.
- El `status` del procedimiento es `scaffold` o `placeholder`.
- `rules.yaml` declara que las reglas no están verificadas.
- `liability_backed` es `false` y quien llama pidió una salida asegurada o vinculante.

No inventes tipos, umbrales, plazos, identificadores BOE ni versiones normativas. No trates los esquemas de andamiaje como motores de cálculo verificados.

## 5. Rastro de auditoría obligatorio

Una ejecución de procedimiento está incompleta si la salida no contiene el bloque de trazabilidad exigido por `output.schema.json`:

- `input_hash`: SHA-256 de la entrada anonimizada
- `rules_version`
- `output_hash`
- `verification_timestamp`
- `human_review_checklist`: de 3 a 5 puntos que el asesor debe revisar antes de aprobar el borrador

Añade el mismo evento a `workspace/clients/<sha256_nif>/audit_log.jsonl`. Los registros de auditoría no deben contener identificadores en claro ni la sal local.

## 6. Código abierto local frente a HTTP 402

El trabajo local de código abierto de este repositorio es sin autenticación, Draft-Only y se ejecuta en la máquina del despacho: anonimización del airlock, validación de esquemas, aislamiento de clientes, rastros de auditoría y montaje de borradores de andamiaje.

Cualquier llamada HTTP 402 / x402 / MPP queda fuera de la ejecución local. Antes de esa llamada, el protocolo exige un preflight HTTP 422 que simule coste, alcance y requisitos para que una persona o una política de presupuesto la apruebe o la rechace. Este repositorio no implementa esos servicios remotos y el código del airlock o de los procedimientos no debe llamarlos.

Si una tarea necesita acceso en vivo a DEHú, agregación PSD2, investigación doctrinal vinculante, un oráculo asegurado o un traspaso a un nodo humano, detente en local, prepara un expediente e informa de que el paso queda fuera del límite local Draft-Only de este repositorio.

## 7. Protocolo de ejecución

1. Carga este fichero, `SKILL.md`, `manifest.json` y solo la carpeta del procedimiento objetivo.
2. Confirma que `execution_mode` es `DRAFT_ONLY` y que `airlock_required` es `true`.
3. Carga la sal local desde el entorno o el keyring del sistema. Usa `~/.openprocedures/salt` con modo 600 solo si el keyring no está disponible. En demo usa la sal sintética fija. Aborta si no puede obtener una sal válida fuera de demo.
4. Sanitiza cada carga de cliente con el airlock.
5. Resuelve el espacio de trabajo con `--client` (alias opaco) y confina todas las rutas a ese directorio. Rechaza NIF, NIE o CIF en la CLI.
6. Comprueba la frescura normativa. Si no está verificada, detén los cálculos y continúa solo con un borrador de andamiaje explícitamente no verificado cuando se haya pedido el montaje de andamiaje.
7. Valida la entrada contra `input.schema.json`.
8. Produce un borrador local conforme a `output.schema.json`, incluido el bloque de auditoría.
9. Añade el evento de auditoría. Presenta la lista de revisión humana. Detente.

## 8. Política de idioma

El inglés es el idioma principal de OpenProcedures. Cada repositorio de país usa el idioma local principal de ese país. Este repositorio está en español (castellano), salvo `README.md`, que está en inglés. No se incluye texto en catalán, ni en el contenido ni en los nombres de archivos, directorios o identificadores locales.

Se conservan la sintaxis de los lenguajes de programación, los nombres estándar de archivos del proyecto, los identificadores compartidos de la API del núcleo, los campos de protocolo, los textos de las licencias y el nombre del check de CI `scaffold`.

## 9. Qué no deben hacer los agentes

- Presentar trámites o llamar a APIs de administraciones.
- Saltar el airlock.
- Escribir fuera del directorio del cliente activo.
- Registrar o confirmar la sal o valores reales de NIF/NIE/CIF.
- Marcar como verificadas reglas que no lo están.
- Tratar como implementados los marcadores de fase posterior (TicketBAI, SILTRA, Modelo 200, LPH/CCCat).
- Debilitar tests o checks de CI para obtener un resultado positivo.
- Compartir datos reales de clientes, sales o credenciales en incidencias, pull requests, debates o registros.
