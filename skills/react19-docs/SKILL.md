---
name: react19-docs
description: Consulta la documentación oficial de React 19 (react.dev, incluyendo Hooks, Server Components, Server Actions, React Compiler, React DOM y Learn) indexada en nous-brain (area "React19"). Úsala cuando el usuario trabaje con React 19 o pregunte por APIs, hooks o guías de React.
---

# React 19 Docs (`nous-brain`)

Usa las herramientas MCP de `nous-brain` para consultar la documentación oficial de **React 19** antes de responder o generar código:

1. **Buscar:** llama `brain_search` con `area: "React19"` y `query` descriptiva (ej. `"useActionState form action"`, `"useOptimistic"`, `"useEffect dependencies"`, `"server components"`).
2. **Leer completo:** llama `brain_get_doc` con `area: "React19"` y el `rel_path` devuelto por `brain_search` cuando necesites la referencia completa de un hook o API.

## Reglas
- Cita siempre el `rel_path` consultado en `React19`.
- No asumas patrones deprecados de React < 19 sin verificar en `area: "React19"`.
