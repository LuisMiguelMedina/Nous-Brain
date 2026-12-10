---
name: nodejs26-docs
description: Consulta la documentación oficial de Node.js API (nodejs.org/docs/latest/api) indexada en nous-brain (area "NodeJS26"). Úsala cuando el usuario trabaje con Node.js o pregunte por módulos nativos (fs, fetch, crypto, streams, test runner, http, worker_threads, etc.).
---

# Node.js 26 Docs (`nous-brain`)

Usa las herramientas MCP de `nous-brain` para consultar la documentación oficial de **Node.js** antes de responder o generar código:

1. **Buscar:** llama `brain_search` con `area: "NodeJS26"` y `query` descriptiva (ej. `"node:test mock"`, `"fs promises readFile"`, `"crypto createCipheriv"`, `"fetch AbortSignal"`).
2. **Leer completo:** llama `brain_get_doc` con `area: "NodeJS26"` y el `rel_path` devuelto por `brain_search` cuando necesites firmas o ejemplos completos.

## Reglas
- Cita siempre el `rel_path` consultado en `NodeJS26`.
- Verifica estabilidad, firmas y opciones nativas de Node.js en `area: "NodeJS26"` antes de recomendar APIs o librerías externas.
