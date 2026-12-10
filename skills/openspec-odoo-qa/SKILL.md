---
name: openspec-odoo-qa
description: Audita una implementación OpenSpec en Odoo 19 o 20 verificando contratos de código, estándares de Odoo en nous-brain, pruebas automatizadas y ejecución de casos de uso end-to-end con Cursor Browser. Úsala cuando el usuario pida hacer QA, revisar cumplimiento de specs/normas o probar user cases en navegador.
---

# OpenSpec + Odoo QA (`nous-brain` + Cursor Browser)

Verifica que la implementación de `openspec/changes/<change-name>/` cumpla al 100% con la especificación OpenSpec, las normas de código y seguridad de Odoo, las pruebas automatizadas y los casos de uso reales en navegador.

## 1. Alcance y fuentes de verdad
1. Lee `openspec/changes/<change-name>/`:
   - `proposal.md`, `specs/<capability>/spec.md`, `design.md` y `tasks.md`.
2. Identifica la versión de Odoo (`19` -> `odoo19` / `odoo-19-code`, `20` -> `odoo20` / `odoo-20-code`) y revisa las normas locales del proyecto si existen.
3. Inspecciona todos los archivos creados o modificados por el cambio.

## 2. Auditoría de contratos y estándares (`nous-brain`)
Contrasta el código implementado contra `nous-brain` (`brain_search` / `brain_get_doc`):

1. **Trazabilidad OpenSpec:**
   - ¿Cada requisito `ADDED` / `MODIFIED` / `REMOVED` y cada `Scenario` de `specs/` está cubierto?
   - ¿Todas las tareas de `tasks.md` están completadas (`[x]`) sin desviaciones no autorizadas?
2. **Contratos con el core de Odoo (`odoo-19-code` / `odoo-20-code`):**
   - ¿Los `_inherit`, llamadas `super()`, firmas de métodos y XML IDs de `<xpath>` existen realmente en la versión objetivo?
3. **Estándares oficiales de calidad y seguridad (`odoo19` / `odoo20`):**
   - **ORM & Rendimiento:** `@api.depends` completos, sin queries N+1 en loops, `sudo()` estrictamente acotado, manejo de excepciones con `UserError` / `ValidationError` sin exponer trazas internas.
   - **Seguridad & Multi-compañía:** todo modelo nuevo tiene entrada en `ir.model.access.csv`; se respeta `allowed_company_ids` y permisos de grupo.
   - **Vistas & OWL:** herencia solo por `<xpath>`, sin estilos inline ni antipatrones JS/OWL.
   - **Estilo y limpieza:** linters (`ruff`, `black`) y convenciones de nombres sin código muerto ni `print()`.

## 3. Pruebas automatizadas
1. Ejecuta linters del proyecto (`ruff check .`, `black --check .` o equivalentes).
2. Ejecuta los tests del módulo (`odoo-bin` / suite configurada) y verifica que existan tests para happy path y edge cases de los métodos/campos nuevos.
3. Registra exactamente qué comandos se corrieron y su resultado real (sin omitir fallos ni pruebas saltadas).

## 4. Casos de uso end-to-end con Cursor Browser
A partir de los `#### Scenario:` de `specs/<capability>/spec.md`, define una matriz de **User Cases** (flujo feliz, validaciones, permisos/roles y casos borde) y ejecútalos usando **Cursor Browser**:

1. **Preparación:** abre la URL de la instancia Odoo objetivo en Cursor Browser e inicia sesión con el usuario/rol adecuado para cada escenario.
2. **Ejecución de cada User Case:**
   - Navega por el menú o acción correspondiente hasta la vista/pantalla del cambio.
   - Interactúa como usuario real: crea/edita registros, ejecuta botones, wizards, flujos de POS o reportes.
   - Verifica el resultado visual en pantalla y recarga si es necesario para confirmar persistencia en base de datos.
   - Revisa la consola del navegador y peticiones de red/RPC para confirmar que no hay errores JS, tracebacks de Odoo ni respuestas HTTP 4xx/5xx inesperadas.
3. **Evidencia:** documenta por cada User Case el estado (`PASS` / `FAIL`), pasos ejecutados y comportamiento observado.
   - Si falta URL, credenciales o la instancia no está levantada, repórtalo como bloqueado sin inventar resultados de navegador.

## 5. Reporte final de QA
Presenta un reporte claro y accionable:
1. **Hallazgos de auditoría** ordenados por severidad (`Critical`, `Major`, `Minor`, `Cosmetic`), indicando archivo/línea, norma o requisito violado y corrección concreta.
2. **Resultados de linters y tests automatizados**.
3. **Matriz de User Cases (Cursor Browser)** con evidencia `PASS` / `FAIL`.
4. **Veredicto:** `Aprobado para Archive (openspec archive)` o `Requiere correcciones` (listando bloqueantes).
