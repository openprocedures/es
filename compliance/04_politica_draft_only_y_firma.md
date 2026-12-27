# Política Draft-Only y firma profesional (borrador)

**Estado:** borrador de plantilla. Pendiente de revisión por un profesional cualificado.  
**No es** una política aprobada ni una autorización para presentar trámites.

## 1. Principio

OpenProcedures España solo puede leer, validar y generar borradores locales, ficheros de trabajo e informes de apoyo. No puede presentar declaraciones ni realizar actos irreversibles ante la AEAT, la TGSS, el Registro Mercantil u otra administración.

## 2. Qué produce la herramienta

- Texto o JSON anonimizado.
- Un borrador local marcado como Draft-Only y pendiente de revisión humana.
- Un bloque de auditoría con hashes, versión de reglas, marca de tiempo y lista de revisión humana.
- Un apunte en el registro local del cliente.

## 3. Qué no produce la herramienta

- Un asiento registral o una presentación telemática.
- Una firma con certificado digital.
- Un cálculo fiscal presentado como verificado y vinculante. La Fase 1 calcula borradores; varias reglas siguen `unverified` y `liability_backed` es falso.
- Una salida con `liability_backed: true`.

## 4. Firma y presentación

La revisión final, el certificado digital y la presentación oficial corresponden exclusivamente al profesional habilitado, fuera de este repositorio, con sus propios sistemas.

Ningún agente ni script de este repositorio debe recibir instrucciones para «presentar ya» un modelo.

## 5. Condiciones para usar un borrador

1. El airlock se ejecutó.
2. El trabajo quedó en la carpeta del cliente correcto.
3. El aviso de normativa no verificada se leyó.
4. La lista de revisión humana se completó.
5. Una persona responsable decidió el siguiente paso.

## 6. Servicios remotos

`manifest.json` declara campos de protocolo HTTP 422/402 para servicios remotos. Este repositorio no implementa esos servicios. Una llamada HTTP 402, si existiera fuera de este código, exigiría un preflight HTTP 422. El código local no realiza esas llamadas.

## 7. Incumplimiento

Si alguien intenta añadir una vía de presentación automática, el cambio debe rechazarse. El modo Draft-Only es una restricción estructural del repositorio.
