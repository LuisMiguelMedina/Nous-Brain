---
name: python314-docs
description: Consulta la documentación oficial de Python 3.14 en español (python-docs-es.readthedocs.io/es/3.14) indexada en nous-brain (area "Python314"). Úsala cuando el usuario trabaje con Python 3.10–3.14 o pregunte por biblioteca estándar, sintaxis, typing, asyncio, pathlib, etc.
---

# Python 3.14 Docs (`nous-brain`)

Usa las herramientas MCP de `nous-brain` para consultar la documentación oficial de **Python 3.14** antes de responder o generar código:

1. **Buscar:** llama `brain_search` con `area: "Python314"` y `query` descriptiva (ej. `"asyncio TaskGroup"`, `"typing TypeVar PEP 695"`, `"pathlib Path"`, `"dataclasses"`).
2. **Leer completo:** llama `brain_get_doc` con `area: "Python314"` y el `rel_path` devuelto por `brain_search` cuando necesites la referencia completa.

## Reglas
- Cita siempre el `rel_path` consultado en `Python314`.
- Verifica compatibilidad de versión cuando el proyecto use Python 3.10 o 3.12 (ej. Odoo 19/20).
