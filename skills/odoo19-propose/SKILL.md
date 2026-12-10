---
name: odoo19-propose
description: Propone cambios para Odoo 19 usando Spec-Driven Development de OpenSpec (proposal.md, specs/, design.md, tasks.md) combinado con la documentación oficial de Odoo 19 (area "odoo19") en nous-brain. Úsala cuando el usuario pida proponer, diseñar o especificar un cambio o módulo en Odoo 19.
---

# Odoo 19 + OpenSpec Propose (`nous-brain`)

Genera una propuesta OpenSpec completa en `openspec/changes/<change-name>/` para **Odoo 19.0**, respaldada por la documentación oficial indexada en `nous-brain` (`area: "odoo19"`).

## 1. Preparación de OpenSpec
1. **Verifica el entorno OpenSpec** en el workspace:
   - Si no existe `openspec/`, indica o ejecuta `openspec init` (CLI `@fission-ai/openspec`: `irm https://openspec.dev/cli/install.ps1 | iex` o `npm install -g @fission-ai/openspec@latest`).
2. **Define `<change-name>`** en `kebab-case` claro (ej. `pos-loyalty-tiers`, `sale-approval-workflow`).

## 2. Investigación obligatoria en `nous-brain` (`area: "odoo19"`)
Antes de escribir el diseño o las especificaciones:
1. Usa `brain_search` con `area: "odoo19"` para consultar:
   - Capacidades estándar de Odoo 19 (¿ya existe en core o se extiende?).
   - Arquitectura funcional y técnica del módulo objetivo (modelos, vistas, seguridad, acciones, reportes, OWL/POS, Odoo Online vs Odoo.sh/On-Premise).
   - Reglas de negocio, permisos y limitaciones oficiales de Odoo 19.
2. Usa `brain_get_doc` (`area: "odoo19"`) sobre los resultados más relevantes para leer el contenido completo antes de asumir comportamientos.
3. Si el cambio involucra base de datos externa o reglas internas del usuario, consulta también `area: "db"` si aplica.

> **Regla estricta:** Nunca inventes módulos, modelos, opciones de configuración ni capacidades de Odoo 19 que no hayas verificado en `nous-brain`.

## 3. Artefactos a generar en `openspec/changes/<change-name>/`

### 3.1 `proposal.md`
- **Why / Problem:** Problema de negocio y objetivo del cambio.
- **Target:** `Odoo 19.0`, tipo de entorno (`Odoo Online`, `Odoo.sh` o `On-Premise`) y módulos afectados.
- **Scope (In / Out):** Qué entra y qué queda explícitamente fuera.
- **Risks & Dependencies:** Dependencias de módulos estándar/custom y riesgos funcionales.

### 3.2 `specs/<capability>/spec.md`
Organiza los requisitos en delta specs estándar de OpenSpec:
- `## ADDED Requirements`
- `## MODIFIED Requirements`
- `## REMOVED Requirements`

Cada requisito debe incluir escenarios verificables con formato `#### Scenario: <nombre>` (`WHEN ... THEN ...`) que luego se validarán en `odoo19-qa` con Cursor Browser.

### 3.3 `design.md`
- Arquitectura técnica alineada con la documentación consultada en `area: "odoo19"` (cita los `rel_path` consultados).
- Modelos a crear/heredar (`_name` / `_inherit`), campos principales, lógica ORM, vistas (`<xpath>`), seguridad (`ir.model.access.csv`, record rules, multi-compañía) y componentes OWL si aplica.
- Decisiones técnicas y alternativas descartadas.

### 3.4 `tasks.md`
Checklist ordenado y accionable (`- [ ] ...`) agrupado por fase (estructura/manifest, modelos/seguridad, vistas/OWL, tests automatizados, verificación QA) para que `odoo19-apply` lo ejecute paso a paso.

## 4. Cierre de la propuesta
- Resume los archivos creados en `openspec/changes/<change-name>/`.
- Lista los `rel_path` de `odoo19` consultados y cualquier pregunta abierta antes de pasar a `odoo19-apply`.
