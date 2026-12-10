---
name: odoo19-ux
description: Diseña interfaces y experiencias de usuario nativas para Odoo 19 combinando el workflow de la familia Intent (/blueprint, /journey, /organize, /wireframe, /articulate, /fortify, /include, /evaluate) con los patrones UI nativos de Odoo 19 (views XML, widgets, OWL 2) consultados en nous-brain. Úsala cuando el usuario pida diseñar o mejorar la UX/UI de un módulo, vista, wizard o flujo en Odoo 19.
---

# Odoo 19 UX/UI Workflow (`Intent` + `nous-brain`)

Diseña interfaces limpias, intuitivas y 100% nativas para **Odoo 19.0** siguiendo el workflow estructurado de la familia **Intent** y verificando cada componente visual directamente contra el código y guías oficiales de Odoo 19 en `nous-brain`.

## 1. Investigación previa obligatoria en `nous-brain`
Antes de proponer vistas o componentes:
1. Consulta `area: "odoo-19-code"` (`brain_search` / `brain_get_doc`) para revisar cómo diseña Odoo 19 las vistas nativas del módulo relacionado (`form`, `list`, `kanban`, `search`, `activity`, `chatter`, widgets, `ribbon`, `oe_button_box`, OWL).
2. Consulta `area: "odoo19"` para validar convenciones oficiales de UI, atributos de vistas en Odoo 19 (ej. `invisible="..."`, `readonly="..."`, `<list>` en lugar de `<tree>`, `<chatter/>`) y patrones OWL 2.

> **Principio base:** Prioriza siempre componentes y patrones nativos de Odoo 19 antes de inventar CSS o componentes custom.

## 2. Workflow paso a paso (Familia Intent → Odoo 19 Nativo)

### Paso 1: Sistema y Flujo (`/intent` + `/blueprint` + `/journey`)
- Define **quién usa la pantalla** (rol/grupo de seguridad), qué tarea quiere resolver y qué pasa detrás (modelos, estados, permisos, integraciones o wizards).
- Traza el recorrido completo: punto de entrada (menú/botón inteligente) → vista de lista/kanban → formulario/wizard → confirmación/error → siguiente paso.

### Paso 2: Arquitectura de Información (`/organize`)
- Define menús (`ir.ui.menu`), acciones (`ir.actions.act_window`), vistas habilitadas (`list,kanban,form,search`) y filtros/agrupaciones por defecto en `<search>`.
- Decide qué va en la vista principal y qué pasa a pestañas (`<notebook>`/`<page>`) o smart buttons (`oe_button_box`) para no saturar la pantalla.

### Paso 3: Anatomía Nativa de Vistas (`/wireframe` + `odoo-19-code`)
Materializa la estructura usando exactamente las piezas nativas de Odoo 19:
- **Formulario (`<form>`):**
  - `<header>` con acciones primarias (`class="btn-primary"`), secundarias (`class="btn-secondary"`) y `widget="statusbar"`.
  - `<sheet>` con `oe_button_box` (smart buttons con `widget="statinfo"`), `widget="web_ribbon"` para estados clave, `oe_title` para el campo principal, `<group>` en 2 columnas balanceadas y `<notebook>` para secciones secundarias.
  - `<chatter/>` al pie del formulario cuando el modelo hereda `mail.thread` / `mail.activity.mixin`.
- **Lista (`<list>`) y Kanban (`<kanban>`):**
  - Columnas esenciales, `decoration-*` semánticos (`decoration-info`, `decoration-success`, `decoration-warning`, `decoration-danger`), `widget="badge"` y `optional="show"`/`"hide"` para columnas secundarias.
- **Herencia y estilo:**
  - En vistas heredadas, usa exclusivamente `<xpath>`. Prohibidos estilos inline (`style="..."`); usa clases Bootstrap/Odoo y variables SCSS nativas.

### Paso 4: Microcopy, Estados Límite y Accesibilidad (`/articulate` + `/fortify` + `/include`)
- **Microcopy en español claro:** etiquetas concisas, `placeholder` útiles, `help` en campos no obvios y `no_content_help` accionable para el estado vacío (`empty state`) de la acción de ventana.
- **Resiliencia (`/fortify`):** define qué ocurre cuando no hay registros, cuando falta un campo requerido, cuando hay carga/latencia o cuando falla una validación (`UserError` / `ValidationError` accionables, sin errores técnicos crudos).
- **Accesibilidad (`/include`):** orden lógico de tabulación, contraste nativo de Odoo, etiquetas visibles en todos los campos e iconos con `title`/`aria-label` cuando aplique.

### Paso 5: Auditoría UX y Pase a Implementación (`/evaluate`)
- Revisa el diseño contra heurísticas de usabilidad y antipatrones (sobrecarga cognitiva, demasiados clics, botones destructivos sin confirmación `confirm="..."`, listas sin filtros útiles).
- Entrega la especificación UI lista para pasar a `odoo19-propose` / `odoo19-apply`, y recuerda que cualquier vista modificada requerirá pruebas de UI obligatorias en `odoo19-qa`.
