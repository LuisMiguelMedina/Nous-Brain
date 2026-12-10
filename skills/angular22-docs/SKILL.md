---
name: angular22-docs
description: Consulta la documentación oficial de Angular v22 (angular.dev, incluyendo v22 events, signals, standalone, SSR, routing, forms, CLI y API reference) indexada en nous-brain (area "Angular22"). Úsala cuando el usuario trabaje con Angular 22 o pregunte por APIs, guías o novedades de Angular v22.
---

# Angular 22 Docs (`nous-brain`)

Usa las herramientas MCP de `nous-brain` para consultar la documentación oficial de **Angular v22** antes de responder o generar código:

1. **Buscar:** llama `brain_search` con `area: "Angular22"` y `query` descriptiva (ej. `"signals input computed"`, `"v22 release events"`, `"ssr hydration"`, `"standalone router"`).
2. **Leer completo:** llama `brain_get_doc` con `area: "Angular22"` y el `rel_path` devuelto por `brain_search` cuando necesites la API o ejemplo completo.

## Reglas
- Cita siempre el `rel_path` consultado en `Angular22`.
- No asumas APIs de versiones anteriores (Angular < 19/20) sin verificar en `area: "Angular22"`.
