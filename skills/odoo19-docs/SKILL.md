---
name: odoo19-docs
description: Consulta la documentación oficial de Odoo 19 (es_419) almacenada en Nous-Brain antes de diseñar, desarrollar o depurar módulos y funciones de Odoo 19.
---

# Documentación Oficial Odoo 19 (Nous-Brain)

Antes de responder sobre APIs, ORM, vistas XML, OWL, POS, contabilidad, localización o módulos estándar de Odoo 19:

1. Llama a `brain_search` del MCP `nous-brain` con:
   - `area`: `"odoo19"`
   - `query`: términos técnicos en español o inglés (ej. `"pos order line owl"`, `"ir.model.access orm"`, `"xml xpath herencia"`)
   - `limit`: `5`
2. Si necesitas leer la guía completa, llama a `brain_get_doc(area="odoo19", rel_path="...")`.
3. Basa tu respuesta en la documentación oficial de Odoo 19 recuperada, sin inventar APIs ni mezclar versiones anteriores.
