---
name: typescript7-docs
description: Consulta la documentación oficial de TypeScript (typescriptlang.org/docs y tsconfig) indexada en nous-brain (area "Typescript7"). Úsala cuando el usuario trabaje con TypeScript o pregunte por tipos, genéricos, narrowing, decorators, módulos, tsconfig o release notes.
---

# TypeScript 7 Docs (`nous-brain`)

Usa las herramientas MCP de `nous-brain` para consultar la documentación oficial de **TypeScript** antes de responder o generar código:

1. **Buscar:** llama `brain_search` con `area: "Typescript7"` y `query` descriptiva (ej. `"satisfies operator"`, `"generics constraints"`, `"tsconfig moduleResolution"`, `"utility types"`).
2. **Leer completo:** llama `brain_get_doc` con `area: "Typescript7"` y el `rel_path` devuelto por `brain_search` cuando necesites la explicación o ejemplos completos.

## Reglas
- Cita siempre el `rel_path` consultado en `Typescript7`.
- Verifica opciones de `tsconfig.json` y reglas de tipado en `area: "Typescript7"` antes de recomendar flags o patrones.
