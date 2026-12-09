---
name: dotnet-convenciones
description: Consulta tus convenciones privadas de código .NET en Nous-Brain antes de diseñar o revisar clases, modelos, DataAccess, Request/Response o firma SHA1.
---

# Convención de Código .NET (Nous-Brain)

Antes de crear, modificar o revisar código C# / .NET:

1. Llama a `brain_search` del MCP `nous-brain` con:
   - `area`: `"dotnet"`
   - `query`: los términos relevantes (ej. `"clases models dataaccess"`, `"request response nullable"`, `"firma electronica sha1"`)
   - `limit`: `5`
2. Si necesitas el documento completo, llama a `brain_get_doc(area="dotnet", rel_path="convencion_codigo_dotnet.md")`.
3. Aplica estrictamente la estructura (`Models/<Plural>`, `DataAccess`/`Handlers` estáticos, `RequestBase`/`ResponseBase`, `Nullable`, firma SHA1) sin copiar el archivo privado en repositorios externos.
