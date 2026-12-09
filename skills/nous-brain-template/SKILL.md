---
name: nous-brain-ejemplo
description: Ejemplo de skill personal que consulta tu servidor privado Nous-Brain antes de diseñar o revisar código.
---

# Skill Personal conectada a Nous-Brain

Antes de responder sobre esta especialidad:

1. Consulta tu área privada en **Nous-Brain** llamando al MCP `brain_search`:
   - `area`: `"ejemplo_estilo"` (cámbialo por tu carpeta en `knowledge/`)
   - `query`: resume en 3-6 palabras clave el tema que preguntó el usuario
   - `limit`: `4`
2. Si necesitas el documento completo, llama a `brain_get_doc(area="ejemplo_estilo", rel_path="...")`.
3. Aplica exactamente los estándares encontrados sin copiar los documentos privados dentro del repositorio de terceros.
