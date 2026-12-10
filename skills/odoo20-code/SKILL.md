---
name: odoo20-code
description: Consulta el código fuente oficial de Odoo 20 Enterprise en Nous-Brain (área odoo-20-code) antes de heredar modelos, vistas XML, componentes OWL o métodos del core.
---

# Código Fuente Oficial Odoo 20 (Nous-Brain)

Antes de heredar o modificar comportamiento estándar de Odoo 20:

1. Llama a `brain_search` del MCP `nous-brain` con:
   - `area`: `"odoo-20-code"`
   - `query`: nombres de modelo, método, clase o XML ID (ej. `"pos_order_line _compute_price"`, `"account_move action_post"`, `"ProductCard owl"`)
   - `limit`: `6`
2. Si necesitas inspeccionar el archivo fuente completo (`.py`, `.xml`, `.js`), llama a `brain_get_doc(area="odoo-20-code", rel_path="...")`.
3. Basa tus herencias (`_inherit`, `super()`, `<xpath>`) únicamente en los símbolos y firmas reales encontrados en `odoo-20-code`.
