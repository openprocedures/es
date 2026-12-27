# OpenProcedures Espanya — El teu copilot procedimental obert per a despatxos i assessories

No et substitueix. T'elimina la feina repetitiva i et protegeix davant la IA.

Aquest repositori és la implementació de referència d'OpenProcedures per a Espanya. Avui és un **bastiment local**: prepara l'espai de treball, anonimitza dades i deixa esborranys per a revisió humana. **Encara no calcula** liquidacions verificades d'impostos, nòmines, societats ni comunitats de propietaris.

## Les 4 garanties

- **100% local i alineat amb el RGPD.** Les dades fiscals i bancàries dels teus clients es tracten a la teva màquina. El filtre Airlock substitueix NIF, IBAN i altres identificadors per testimonis abans de qualsevol altre procés. Aquest repositori no entrena models amb dades de clients.
- **Mode Draft-Only (tu signes, tu manes).** El sistema no pot presentar impostos ni fer tràmits a l'AEAT, la Seguretat Social o una altra administració. Genera esborranys locals i fitxers de treball per a revisió. La revisió final i la presentació amb certificat digital continuen sent teves.
- **Zero migració com a objectiu.** OpenProcedures no demana substituir A3 Software, Sage, Holded, Diez Software o un altre ERP. Els adaptadors d'`integrations/` estan previstos i **encara no estan implementats**.
- **Codi obert, llicència dual MIT i Apache 2.0.** Pots triar la llicència MIT (`LICENSE-MIT`) o l'Apache 2.0 (`LICENSE-APACHE`). El fitxer `LICENSE` explica la llicència dual `MIT AND Apache-2.0`. No hi ha cap caixa negra: pots auditar el codi.

## Pack «Despatx Segur»

Si et preocupa la protecció de dades o la transparència dels sistemes d'IA, obre el directori [`compliance/`](compliance/):

- `01_registre_activitats_rgpd.md`
- `02_guia_bones_practiques_empleats.md`
- `03_annex_transparencia_eu_ai_act.md`
- `04_politica_draft_only_i_signatura.md`

Són **plantilles en esborrany**, pendents de revisió per un professional qualificat. No constitueixen assessorament jurídic ni una aprovació de l'AEPD o d'un altre organisme.

## Abast actual

**Bastiment (scaffold), no estable i sense càlcul verificat:**

- Model 036 — declaració censal
- Model 303 — autoliquidació d'IVA
- Model 130 — pagament fraccionat d'IRPF
- Model 111 — retencions i ingressos a compte
- Model 115 — retencions per arrendaments urbans
- Model 347 — operacions amb terceres persones
- Model 349 — operacions intracomunitàries

Cada carpeta inclou guia humana, instruccions per a agents, esquemes JSON i exemples sintètics. `rules.yaml` declara que les regles **no estan verificades**.

**Fases posteriors, només marcadors de posició (no implementats):**

- TicketBAI (hisendes forals)
- SILTRA / TGSS
- Model 200 — Impost sobre Societats
- LPH / Codi Civil de Catalunya

Les metadades normatives de `manifest.json` són buides o marcades com a no verificades. `liability_backed` és `false`.

## Com usar-lo en local

```bash
python3 -m pip install -r requirements.txt
export OPENPROCEDURES_LOCAL_SALT='tria-una-sal-local-de-16-o-mes'
python3 -m openprocedures_es --procedure es.aeat.303 --identifier 12345678Z --input procedures/fiscal/aeat/303/examples/input.synthetic.json
```

Fes servir només identificadors sintètics a les proves. No confirmis la sal ni dades reals de clients.

## Com informar d'un problema

- Error de procediment, cas límit o documentació: obre una incidència en aquest repositori amb dades sintètiques.
- Problema de seguretat o fuita de dades: segueix [`SECURITY.md`](SECURITY.md) i no publiquis el detall en una incidència oberta.
- Conducta, contribucions i suport: [`CONTRIBUTING.md`](CONTRIBUTING.md), [`GOVERNANCE.md`](GOVERNANCE.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) i [`SUPPORT.md`](SUPPORT.md).
- Aquest és un projecte públic de codi obert. Les contribucions es fan des d'un fork i una pull request. No comparteixis dades reals de clients.

## Límit local i protocol HTTP 422 / 402

La feina d'aquest repositori és local, gratuïta i sense autenticació: airlock, aïllament, validació i esborranys. `manifest.json` declara els camps de protocol HTTP 422/402 per a serveis remots. Aquest repositori **no implementa** aquests serveis i el codi local no els crida. Qualsevol crida HTTP 402 exigeix abans un preflight HTTP 422.

## Llicència

Llicència dual: **MIT AND Apache-2.0**. El destinatari pot triar la llicència MIT o l'Apache 2.0. Textos complets: [`LICENSE-MIT`](LICENSE-MIT) i [`LICENSE-APACHE`](LICENSE-APACHE). Resum: [`LICENSE`](LICENSE).

Versions: [castellano](README.es.md) · [README.md](README.md)
