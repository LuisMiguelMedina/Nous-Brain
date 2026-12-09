---
name: odoo20-docs
description: Consulta la documentación oficial de Odoo 20 (es_419) almacenada en Nous-Brain antes de diseñar, desarrollar o depurar módulos y funciones de Odoo 20.
---

# Documentación Oficial Odoo 20 (Nous-Brain)

Antes de responder sobre APIs, ORM, vistas XML, OWL, POS, Studio, Odoo Online o módulos estándar de Odoo 20:

1. Llama a `brain_search` del MCP `nous-brain` con:
   - `area`: `"odoo20"`
   - `query`: términos técnicos en español o inglés (ej. `"pos order line owl"`, `"odoo studio automatizaciones"`, `"xml xpath herencia"`)
   - `limit`: `5`
2. Si necesitas leer la guía completa, llama a `brain_get_doc(area="odoo20", rel_path="...")`.
3. Basa tu respuesta en la documentación oficial de Odoo 20 recuperada, sin inventar APIs ni mezclar versiones anteriores.
