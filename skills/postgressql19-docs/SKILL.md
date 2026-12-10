---
name: postgressql19-docs
description: Consulta la documentación oficial de PostgreSQL (postgresql.org/docs/current) indexada en nous-brain (area "PostgresSQL19"). Úsala cuando el usuario trabaje con PostgreSQL o pregunte por SQL, índices, tipos de datos, funciones, tuning, backups o administración.
---

# PostgreSQL 19 Docs (`nous-brain`)

Usa las herramientas MCP de `nous-brain` para consultar la documentación oficial de **PostgreSQL** antes de responder o generar SQL/configuración:

1. **Buscar:** llama `brain_search` con `area: "PostgresSQL19"` y `query` descriptiva (ej. `"CREATE INDEX CONCURRENTLY"`, `"jsonb operators"`, `"VACUUM AUTOVACUUM"`, `"partitioning"`).
2. **Leer completo:** llama `brain_get_doc` con `area: "PostgresSQL19"` y el `rel_path` devuelto por `brain_search` cuando necesites la sintaxis o detalle completo.

## Reglas
- Cita siempre el `rel_path` consultado en `PostgresSQL19`.
- Verifica sintaxis y opciones de comandos SQL en `area: "PostgresSQL19"` antes de responder.
