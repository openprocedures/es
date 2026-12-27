# Contribuir casos límite en dos minutos

Esta guía sirve para añadir un caso de regresión **anonimizado** en JSON. No hace falta calcular el impuesto a mano si las reglas del caso siguen sin verificar: dilo en el resultado esperado.

## 1. No uses datos reales

Prohibido incluir:

- facturas reales, tickets o PDF de clientes;
- NIF, NIE o CIF reales;
- IBAN, teléfonos, correos o direcciones reales;
- extractos bancarios o exportaciones de un ERP de producción.

Usa identificadores sintéticos que **no** tengan formato NIF/NIE/CIF. El alias de cliente debe ser opaco, por ejemplo `client_001`.

## 2. Crea el fichero

Guarda el caso en `tests/cases/` con un nombre descriptivo en español, por ejemplo `tests/cases/303_suplido_no_incrementa_base.json`.

Estructura mínima:

```json
{
  "id": "303_suplido_no_incrementa_base",
  "procedure_id": "es.aeat.303",
  "notes": "Un suplido no debe aumentar la base ni la cuota del 303.",
  "input": {},
  "expected": {
    "status": "draft",
    "notes": "Describe la salida esperada o indica que aún no está verificada."
  }
}
```

## 3. Ejecuta los tests

```bash
python3 -m pytest tests/test_phase1_cases.py tests/test_language_policy.py
```

## 4. Abre la contribución

Usa el formulario de caso de procedimiento o una pull request. En el texto, confirma que el caso es sintético. Si un asistente de IA escribió el JSON, revísalo antes de enviarlo.

## Qué no acepta este repositorio

- Casos con datos reales.
- Resultados de cálculo inventados presentados como verificados.
- Texto en catalán, ni en el contenido ni en el nombre del fichero.
