# Lista de evaluación de impacto (art. 35 RGPD) — borrador

**Estado:** borrador inicial. No es una EIPD aprobada ni asesoramiento jurídico.  
Fuente consultada: Reglamento (UE) 2016/679, artículo 35, EUR-Lex, 2026-12-27.

Usar solo como lista de trabajo del despacho:

1. ¿El tratamiento incluye datos fiscales o bancarios de clientes?
2. ¿El airlock se ejecuta antes de cualquier LLM?
3. ¿Los espacios de cliente están aislados por alias?
4. ¿La sal local permanece fuera de git y de los registros?
5. ¿Hay revisión humana antes de cualquier uso oficial?
6. ¿Se ha documentado el riesgo residual?

Campos alineados con `audit_record.json`: `client_alias`, `risk_level`, `review_checklist`, `human_reviewer_signoff`, `draft_only`.
