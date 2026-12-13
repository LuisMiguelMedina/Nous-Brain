---
name: odoo20-apply
description: Implementa paso a paso un cambio OpenSpec (openspec/changes/<change-name>/tasks.md) en Odoo 20 consultando el código fuente oficial (area "odoo-20-code"), las guías de calidad de Odoo 20 (area "odoo20") y la documentación de Python 3.14 (area "Python314") en nous-brain. Úsala cuando el usuario pida aplicar, implementar o desarrollar una propuesta OpenSpec en Odoo 20.
---

# Odoo 20 + OpenSpec Apply (`nous-brain`)

Ejecuta `openspec/changes/<change-name>/tasks.md` tarea por tarea para **Odoo 20.0**, combinando la especificación OpenSpec con el código fuente real (`area: "odoo-20-code"`) y los estándares oficiales (`area: "odoo20"`) en `nous-brain`.

## 1. Lectura del cambio OpenSpec
1. Lee completos los archivos del cambio en `openspec/changes/<change-name>/`:
   - `proposal.md`
   - `specs/<capability>/spec.md`
   - `design.md`
   - `tasks.md`
2. Respeta cualquier constitución o regla local del repositorio (por ejemplo convenciones del proyecto, multi-compañía, idioma de UI/logs).

## 2. Consulta obligatoria antes de editar código
Antes de implementar cada modelo, vista, método o componente OWL:

### 2.1 Código fuente real de Odoo 20 (`area: "odoo-20-code"`)
Usa `brain_search` y `brain_get_doc` en `area: "odoo-20-code"` para verificar:
- Definición exacta del modelo base (`_name`, campos existentes, métodos a extender con `_inherit` y `super()`).
- Firmas exactas de métodos en Odoo 20.0 (sin asumir firmas de Odoo 17/18/19).
- XML IDs reales de vistas, acciones, menús y grupos de seguridad para construir `<xpath>` seguros.
- Componentes OWL, servicios y templates reales si se extiende frontend o POS.

### 2.2 Estándares oficiales de calidad (`area: "odoo20"`)
Usa `brain_search` y `brain_get_doc` en `area: "odoo20"` para alinear el código con las guías oficiales de Odoo 20:
- **Coding guidelines & ORM:** `@api.depends`, `@api.constrains`, `@api.model_create_multi`, batching sin N+1, sin `cr.commit()` innecesarios, `sudo()` acotado al mínimo indispensable.
- **Seguridad:** `ir.model.access.csv` para todo modelo nuevo, reglas de registro (`ir.rule`), respeto a `allowed_company_ids` y permisos de usuario.
- **Vistas y OWL:** herencia exclusivamente por `<xpath>`, nomenclatura estándar de XML IDs (`<modulo>.<tipo>_<descripcion>`), componentes OWL 2 limpios con `static props` y servicios.
- **Tests:** pruebas unitarias/funcionales cubriendo happy path, validaciones y casos borde según la guía oficial de testing de Odoo 20.

### 2.3 Referencia de Python (`area: "Python314"`)
Usa `brain_search` y `brain_get_doc` en `area: "Python314"` para consultar la biblioteca estándar, tipado, manejo de excepciones y buenas prácticas más recientes de Python al escribir código, respetando siempre el rango soportado por Odoo 20 (**Python 3.12–3.14**).

> **Regla estricta:** Nunca adivines un campo, método o XML ID de Odoo 20. Si no aparece en `nous-brain`, búscalo con otro término antes de escribir código.

## 3. Ejecución controlada de `tasks.md`
1. Ejecuta las tareas de `tasks.md` en el orden definido.
2. No agregues funcionalidad fuera de `specs/` ni modifiques el diseño sin actualizar primero `design.md` / `specs/` (si detectas un hueco en la spec, detente y repórtalo al usuario).
3. Al completar cada tarea verificable, marca `[x]` en `openspec/changes/<change-name>/tasks.md`.
4. Ejecuta las pruebas y linters locales disponibles (`ruff`, `black`, tests del módulo) conforme avances.

## 4. Entrega de implementación
Al finalizar todas las tareas:
- Resume los archivos creados/modificados y las tareas marcadas en `tasks.md`.
- Lista las consultas clave realizadas en `odoo-20-code`, `odoo20` y `Python314`.
- Indica que el cambio está listo para auditoría y pruebas de usuario con `odoo20-qa`.
