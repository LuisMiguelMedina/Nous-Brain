---
name: openspec-odoo-apply
description: Implementa paso a paso un cambio OpenSpec (openspec/changes/<change-name>/tasks.md) para Odoo 19 o 20 consultando el código fuente real de Odoo (odoo-19-code / odoo-20-code) y los estándares oficiales de calidad de código en nous-brain. Úsala cuando el usuario pida aplicar, implementar o desarrollar una propuesta OpenSpec en Odoo.
---

# OpenSpec + Odoo Apply (`nous-brain`)

Ejecuta `openspec/changes/<change-name>/tasks.md` tarea por tarea, combinando la especificación OpenSpec con el código fuente real y las guías oficiales de Odoo en `nous-brain`.

## 1. Lectura del cambio OpenSpec
1. Lee completos los archivos del cambio en `openspec/changes/<change-name>/`:
   - `proposal.md`
   - `specs/<capability>/spec.md`
   - `design.md`
   - `tasks.md`
2. Confirma la versión objetivo de Odoo (`19` o `20`) indicada en `proposal.md` (o pregúntala si falta):
   - Odoo 19 -> código `area: "odoo-19-code"`, guías `area: "odoo19"`
   - Odoo 20 -> código `area: "odoo-20-code"`, guías `area: "odoo20"`
3. Respeta cualquier constitución o regla local del repositorio (por ejemplo convenciones del proyecto, multi-compañía, idioma de UI/logs).

## 2. Consulta obligatoria antes de editar código
Antes de implementar cada modelo, vista, método o componente OWL:

### 2.1 Código fuente real (`odoo-19-code` / `odoo-20-code`)
Usa `brain_search` y `brain_get_doc` en el área de código correspondiente para verificar:
- Definición exacta del modelo base (`_name`, campos existentes, métodos a extender con `_inherit` y `super()`).
- Firmas exactas de métodos en la versión objetivo (evitar asumir firmas de versiones anteriores).
- XML IDs reales de vistas, acciones, menús y grupos de seguridad para construir `<xpath>` seguros.
- Componentes OWL, servicios y templates reales si se extiende frontend o POS.

### 2.2 Estándares oficiales de calidad (`odoo19` / `odoo20`)
Usa `brain_search` y `brain_get_doc` en el área de documentación para alinear el código con las guías oficiales de Odoo:
- **Coding guidelines & ORM:** uso correcto de `@api.depends`, `@api.constrains`, `@api.model_create_multi`, batching sin N+1, sin `cr.commit()` innecesarios, `sudo()` acotado al mínimo indispensable.
- **Seguridad:** `ir.model.access.csv` para todo modelo nuevo, reglas de registro (`ir.rule`), respeto a `allowed_company_ids` y permisos de usuario.
- **Vistas y OWL:** herencia exclusivamente por `<xpath>`, nomenclatura estándar de XML IDs (`<modulo>.<tipo>_<descripcion>`), componentes OWL 2 limpios con `static props` y servicios.
- **Tests:** pruebas unitarias/funcionales cubriendo happy path, validaciones y casos borde según la guía oficial de testing de Odoo.

> **Regla estricta:** Nunca adivines un campo, método o XML ID de Odoo. Si no aparece en `nous-brain`, búscalo con otro término antes de escribir código.

## 3. Ejecución controlada de `tasks.md`
1. Ejecuta las tareas de `tasks.md` en el orden definido.
2. No agregues funcionalidad fuera de `specs/` ni modifiques el diseño sin actualizar primero `design.md` / `specs/` (si detectas un hueco en la spec, detente y repórtalo al usuario).
3. Al completar cada tarea verificable, marca `[x]` en `openspec/changes/<change-name>/tasks.md`.
4. Ejecuta las pruebas y linters locales disponibles (`ruff`, `black`, tests del módulo) conforme avances.

## 4. Entrega de implementación
Al finalizar todas las tareas:
- Resume los archivos creados/modificados y las tareas marcadas en `tasks.md`.
- Lista las consultas clave realizadas en `nous-brain` (`odoo-*-code` y `odoo*`).
- Indica que el cambio está listo para la auditoría y pruebas de usuario con `openspec-odoo-qa`.
