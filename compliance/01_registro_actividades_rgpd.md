# Registro de actividades de tratamiento (plantilla en borrador)

**Estado:** borrador inicial, no asesoramiento jurídico formal. Pendiente de revisión y adaptación por el delegado de protección de datos o por un profesional cualificado del despacho.  
**No es** un registro aprobado, ni asesoramiento jurídico, ni una declaración de cumplimiento ante la AEPD u otro organismo.

## 1. Responsable del tratamiento

- Despacho o profesional: _[completar]_
- Datos de contacto: _[completar]_
- Delegado de protección de datos, si existe: _[completar]_

Este repositorio no es el responsable del tratamiento. El responsable es el despacho que usa la herramienta en su propia infraestructura.

## 2. Encargo y alcance de la herramienta

OpenProcedures España es una herramienta local de ayuda procedimental. En el estado actual:

- trata datos únicamente en la máquina del despacho;
- anonimiza identificadores mediante el airlock local antes de cualquier otro proceso;
- genera borradores para revisión humana;
- no presenta escritos ante administraciones;
- no envía datos de clientes a un servicio de OpenProcedures.

## 3. Actividades previstas en esta plantilla

| Actividad | Finalidad descrita | Datos implicados | Conservación |
| --- | --- | --- | --- |
| Preparación de borradores procedimentales | Ayudar al profesional a ordenar información para revisión | Identificadores fiscales, datos económicos y de contacto aportados por el despacho | Solo en el workspace local del cliente |
| Anonimización local (airlock) | Reducir la exposición de identificadores | NIF, NIE, CIF, IBAN, correos, teléfonos, direcciones configuradas | Tokens en el flujo de trabajo; claves y sal solo en local |
| Registro de auditoría local | Dejar rastro de qué borrador se generó | Hashes, versión de reglas, marcas de tiempo, identificador de workspace | `audit_log.jsonl` en el directorio del cliente |

## 4. Base jurídica y categorías

La base jurídica concreta la determina el despacho para cada encargo profesional. Esta plantilla no fija una base jurídica verificada. Categorías habituales a revisar: clientes, representantes, empleados del cliente y terceros que aparecen en facturas o libros.

## 5. Destinatarios y transferencias

En el diseño de este repositorio no hay cesión a OpenProcedures ni transferencia internacional operada por el código local. Si el despacho usa otros encargados (ERP, correo, copias de seguridad), debe añadirlos en su propio registro.

## 6. Medidas técnicas y organizativas descritas por el andamiaje

- Ejecución local y modo Draft-Only.
- Airlock obligatorio antes de tratar contenido de clientes.
- Aislamiento por directorio de alias opaco `workspace/clients/<client_alias>/`, alineado con `audit_record.client_alias`.
- Sal local no versionada.
- Prohibición de presentar trámites desde esta herramienta.
- Revisión humana obligatoria antes de cualquier uso oficial.

Estas medidas son descripción técnica del repositorio, no una certificación.

## 7. Derechos de las personas

El despacho debe documentar cómo atiende acceso, rectificación, supresión, oposición, limitación y portabilidad según su propio procedimiento. Esta plantilla no sustituye ese procedimiento.

## 8. Revisión

Fecha de la plantilla: 2026-12-27.  
Fuente consultada, sin revisión jurídica profesional: Reglamento (UE) 2016/679, artículo 30, EUR-Lex.  
Próxima revisión: cuando un profesional cualificado adapte el texto al despacho real.
