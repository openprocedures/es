# OpenProcedures España — preparación fiscal local y Draft-Only para autónomos de servicios

[![CI](https://github.com/openprocedures/es/actions/workflows/ci.yml/badge.svg)](https://github.com/openprocedures/es/actions/workflows/ci.yml)

OpenProcedures España es la implementación de referencia para autónomos de servicios en territorio común. La versión **0.1.0** es un motor local de Fase 1: anonimiza entradas, aísla espacios de cliente y produce borradores auditables para revisión humana. **No presenta** nada ante la AEAT ni ante otra administración.

Página en inglés: [README.md](README.md)

## Garantías

- **Local primero.** Los datos de clientes permanecen en la máquina del despacho. El airlock sustituye identificadores fiscales, IBAN, correos, teléfonos y direcciones configuradas por tokens.
- **Solo borradores.** Cada artefacto lleva `draft_only: true` y `DRAFT — PENDING HUMAN REVIEW`. La presentación, el certificado y Cl@ve quedan fuera de este repositorio.
- **Aritmética determinista.** Los importes usan `decimal.Decimal` y redondeo half-up a dos decimales. Nunca se usa `float` para dinero.
- **Licencia dual.** MIT AND Apache-2.0. Consulta [`LICENSE`](LICENSE), [`LICENSE-MIT`](LICENSE-MIT) y [`LICENSE-APACHE`](LICENSE-APACHE). Marcas: [`TRADEMARK.md`](TRADEMARK.md).

## Alcance de la Fase 1

Dentro de alcance: persona física autónoma de servicios, estimación directa simplificada, IVA general, sin empleados.

Fuera de alcance (rechazo duro `OUT_OF_SCOPE`): IGIC de Canarias, TicketBAI, Navarra, módulos, prorrata, recargo de equivalencia, SL, OSS/IOSS, nóminas, Modelo 200 y declaraciones anuales.

## Demostración de 60 segundos

```bash
python3 -m pip install -r requirements.txt
python3 -m openprocedures_es demo
```

La demo no necesita variables de entorno. Usa datos sintéticos y escribe libros, resúmenes de casillas y `audit_record.json` en `workspace/clients/client_demo/`.

## Revisión humana

Lee [`DISCLAIMER.md`](DISCLAIMER.md) y [`VERIFICATION.md`](VERIFICATION.md). Algunas reglas están citadas y probadas; otras siguen `unverified`. Un borrador no es una declaración presentada.

## CI

El check obligatorio sigue llamándose `scaffold`. El workflow ejecuta Ruff, mypy, validación de esquemas y pytest.

## Idioma

Este repositorio está en español (castellano), salvo `README.md`, que está en inglés para alcance global. No hay documentación en catalán.
