---
name: db-convenciones
description: Consulta tus convenciones privadas de base de datos en Nous-Brain antes de diseñar o revisar tablas, columnas, esquemas, SPs, funciones, vistas o consultas SQL.
---

# Convenciones de Base de Datos (Nous-Brain)

Antes de crear, modificar o revisar scripts SQL o estructuras de base de datos:

1. Llama a `brain_search` del MCP `nous-brain` con:
   - `area`: `"db"`
   - `query`: los términos relevantes (ej. `"nomenclatura tablas columnas"`, `"procedimientos almacenados vistas"`, `"tipos de datos nolock"`)
   - `limit`: `5`
2. Si necesitas el documento completo, llama a `brain_get_doc(area="db", rel_path="convenciones_base_de_datos.md")`.
3. Aplica estrictamente todas las convenciones encontradas (tablas, columnas, esquemas, `SP_`, `FN_`, `vw`, `WITH (NOLOCK)`, `money`, `UniqueIdentifier`, etc.) sin copiar el archivo privado en repositorios externos.
