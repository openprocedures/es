# OpenProcedures España — Tu copiloto procedimental abierto para despachos y asesorías

No te sustituye. Te elimina el trabajo repetitivo y te protege frente a la IA.

Este repositorio es la implementación de referencia de OpenProcedures para España. Hoy es un **andamiaje local**: prepara el espacio de trabajo, anonimiza datos y deja borradores para revisión humana. **No calcula todavía** liquidaciones verificadas de impuestos, nóminas, sociedades ni comunidades de propietarios.

## Las 4 garantías

- **100% local y alineado con el RGPD.** Los datos fiscales y bancarios de tus clientes se tratan en tu máquina. El filtro Airlock sustituye NIF, IBAN y otros identificadores por tokens antes de cualquier otro proceso. Este repositorio no entrena modelos con datos de clientes.
- **Modo Draft-Only (tú firmas, tú mandas).** El sistema no puede presentar impuestos ni realizar trámites en la AEAT, la Seguridad Social u otra administración. Genera borradores locales y ficheros de trabajo para revisión. La revisión final y la presentación con certificado digital siguen siendo tuyas.
- **Cero migración como objetivo.** OpenProcedures no pide sustituir A3 Software, Sage, Holded, Diez Software u otro ERP. Los adaptadores de `integrations/` están previstos y **aún no están implementados**.
- **Código abierto, licencia dual MIT y Apache 2.0.** Puedes elegir la licencia MIT (`LICENSE-MIT`) o la Apache 2.0 (`LICENSE-APACHE`). El fichero `LICENSE` explica la licencia dual `MIT AND Apache-2.0`. No hay caja negra: puedes auditar el código.

## Pack «Despacho Seguro»

Si te preocupa la protección de datos o la transparencia de sistemas de IA, abre el directorio [`compliance/`](compliance/):

- `01_registre_activitats_rgpd.md`
- `02_guia_bones_practiques_empleats.md`
- `03_annex_transparencia_eu_ai_act.md`
- `04_politica_draft_only_i_signatura.md`

Son **plantillas en borrador**, pendientes de revisión por un profesional cualificado. No constituyen asesoramiento jurídico ni una aprobación de la AEPD u otro organismo.

## Alcance actual

**Andamiaje (scaffold), no estable y sin cálculo verificado:**

- Modelo 036 — declaración censal
- Modelo 303 — autoliquidación de IVA
- Modelo 130 — pago fraccionado de IRPF
- Modelo 111 — retenciones e ingresos a cuenta
- Modelo 115 — retenciones por arrendamientos urbanos
- Modelo 347 — operaciones con terceras personas
- Modelo 349 — operaciones intracomunitarias

Cada carpeta incluye guía humana, instrucciones para agentes, esquemas JSON y ejemplos sintéticos. `rules.yaml` declara que las reglas **no están verificadas**.

**Fases posteriores, solo marcadores de posición (no implementados):**

- TicketBAI (haciendas forales)
- SILTRA / TGSS
- Modelo 200 — Impuesto sobre Sociedades
- LPH / Código Civil de Cataluña

Los metadatos normativos de `manifest.json` están vacíos o marcados como no verificados. `liability_backed` es `false`.

## Cómo usarlo en local

```bash
python3 -m pip install -r requirements.txt
export OPENPROCEDURES_LOCAL_SALT='elige-una-sal-local-de-16-o-mas'
python3 -m openprocedures_es --procedure es.aeat.303 --identifier 12345678Z --input procedures/fiscal/aeat/303/examples/input.synthetic.json
```

Usa solo identificadores sintéticos en pruebas. No confirmes la sal ni datos reales de clientes.

## Cómo informar de un problema

- Error de procedimiento, caso límite o documentación: abre una incidencia en este repositorio con datos sintéticos.
- Problema de seguridad o fuga de datos: sigue [`SECURITY.md`](SECURITY.md) y no publiques el detalle en una incidencia abierta.
- Conducta, contribuciones y soporte: [`CONTRIBUTING.md`](CONTRIBUTING.md), [`GOVERNANCE.md`](GOVERNANCE.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) y [`SUPPORT.md`](SUPPORT.md).
- Este es un proyecto público de código abierto. Las contribuciones se hacen desde un fork y una pull request. No compartas datos reales de clientes.

## Límite local y protocolo HTTP 422 / 402

El trabajo de este repositorio es local, gratuito y sin autenticación: airlock, aislamiento, validación y borradores. `manifest.json` declara los campos de protocolo HTTP 422/402 para servicios remotos. Este repositorio **no implementa** esos servicios y el código local no los llama. Cualquier llamada HTTP 402 exige antes un preflight HTTP 422.

## Licencia

Licencia dual: **MIT AND Apache-2.0**. El destinatario puede elegir la licencia MIT o la Apache 2.0. Textos completos: [`LICENSE-MIT`](LICENSE-MIT) y [`LICENSE-APACHE`](LICENSE-APACHE). Resumen: [`LICENSE`](LICENSE).

Este repositorio está enteramente en español (castellano). El inglés es el idioma principal de OpenProcedures.

Versión equivalente: [README.md](README.md)
