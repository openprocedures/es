# Anexo de transparencia sobre sistemas de IA (borrador)

**Estado:** borrador de plantilla. Pendiente de revisión por un profesional cualificado.  
**No es** una evaluación de conformidad, ni una clasificación jurídica verificada, ni un dictamen sobre el Reglamento europeo de inteligencia artificial.

## 1. Qué sistema describe este anexo

OpenProcedures España es un repositorio de procedimientos y herramientas locales. Puede usarse junto a un agente de IA, pero el cálculo y la presentación oficial no se delegan a ese agente.

En el estado actual del repositorio hay que distinguir dos piezas:

- **(a) Motor determinista de reglas.** `openprocedures_es` aplica reglas matemáticas auditables en Python con `Decimal`. No es un modelo de IA.
- **(b) Uso opcional de un LLM.** Solo puede ayudar a interpretar o explicar. Exige supervisión humana, airlock previo y modo solo borradores.

Además:

- no hay un modelo de IA empaquetado;
- no hay entrenamiento con datos de clientes;
- el agente, si se usa, debe seguir `AGENTS.md`;
- las salidas son borradores locales para revisión humana.

## 2. Papel de las personas

El profesional del despacho conserva:

- la decisión de usar o no un borrador;
- la revisión del contenido;
- la firma y la presentación, si procede, fuera de esta herramienta.

El personal no debe presentar una salida del andamiaje como resultado automático definitivo.

## 3. Datos y contexto

Antes de que un agente vea contenido de clientes, el airlock local debe sustituir los patrones configurados. La sal y las claves de desanonimización no se incluyen en el contexto del modelo.

## 4. Límites que deben comunicarse

- La Fase 1 calcula borradores deterministas. Algunas reglas están citadas; otras siguen `unverified`.
- TicketBAI, SILTRA, Modelo 200 y LPH/CCCat no están implementados.
- Los metadatos normativos globales de `manifest.json` no están verificados.
- Fuente consultada, sin dictamen jurídico: Reglamento (UE) 2024/1689, EUR-Lex, 2026-12-27.
- `liability_backed` es falso: no hay cobertura de responsabilidad civil asociada a la salida.
- La herramienta no puede presentar trámites.

## 5. Supervisión humana

Cada borrador incluye una lista de revisión humana de tres a cinco puntos. El despacho debe exigir esa revisión antes de cualquier uso profesional.

## 6. Registro interno sugerido

El despacho puede anotar:

- fecha de uso;
- procedimiento;
- persona que revisó el borrador;
- si el borrador se descartó o se usó solo como apoyo.

Este anexo no impone un registro legal verificado. Sirve como punto de partida documental.

## 7. Revisión

Actualizar este anexo cuando cambie el alcance del repositorio o cuando un profesional cualificado lo adapte al despacho.
