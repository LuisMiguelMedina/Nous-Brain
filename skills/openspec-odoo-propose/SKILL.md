---
name: openspec-odoo-propose
description: Propone cambios en Odoo (19 o 20) usando Spec-Driven Development de OpenSpec (proposal.md, specs/, design.md, tasks.md) combinado con la documentación oficial de Odoo indexada en nous-brain. Úsala cuando el usuario pida proponer, diseñar, especificar o iniciar un cambio o módulo de Odoo con OpenSpec.
---

# OpenSpec + Odoo Propose (`nous-brain`)

Genera una propuesta OpenSpec completa en `openspec/changes/<change-name>/` respaldada por la documentación oficial de Odoo en `nous-brain`.

## 1. Preparación y selección de versión
1. **Determina la versión objetivo de Odoo** (`19` o `20`) a partir del proyecto o del usuario. Si no está clara, pregúntala antes de redactar specs.
   - Odoo 19 -> `area: "odoo19"`
   - Odoo 20 -> `area: "odoo20"`
2. **Verifica el entorno OpenSpec**:
   - Revisa si existe la carpeta `openspec/` en el workspace.
   - Si no existe, indica o ejecuta `openspec init` (CLI `@fission-ai/openspec`: `irm https://openspec.dev/cli/install.ps1 | iex` o `npm install -g @fission-ai/openspec@latest`).
3. **Define `<change-name>`** en `kebab-case` claro (ej. `pos-loyalty-tiers`, `sale-approval-workflow`).

## 2. Investigación obligatoria en `nous-brain`
Antes de escribir el diseño o las especificaciones:
1. Usa `brain_search` en el área de documentación correspondiente (`"odoo19"` o `"odoo20"`) para consultar:
   - Capacidades estándar de Odoo (¿ya existe en core o se extiende?).
   - Arquitectura funcional y técnica del módulo objetivo (modelos, vistas, seguridad, acciones, reportes, OWL/POS, Odoo Online vs Odoo.sh/On-Premise).
   - Reglas de negocio, permisos y limitaciones oficiales de la versión.
2. Usa `brain_get_doc` sobre los resultados más relevantes para leer el contenido completo antes de asumir comportamientos.
3. Si el cambio involucra base de datos externa o reglas internas del usuario, consulta también `area: "db"` si aplica.

> **Regla estricta:** Nunca inventes módulos, modelos, opciones de configuración ni capacidades de Odoo que no hayas verificado en `nous-brain`.

## 3. Artefactos a generar en `openspec/changes/<change-name>/`

Crea los cuatro archivos estándar de OpenSpec:

### 3.1 `proposal.md`
- **Why / Problem:** Problema de negocio y objetivo del cambio.
- **Target:** Versión de Odoo (`19.0` o `20.0`), tipo de entorno (`Odoo Online`, `Odoo.sh` o `On-Premise`) y módulos afectados.
- **Scope (In / Out):** Qué entra y qué queda explícitamente fuera.
- **Risks & Dependencies:** Dependencias de módulos estándar/custom y riesgos funcionales.

### 3.2 `specs/<capability>/spec.md`
Organiza los requisitos en delta specs claros usando las secciones estándar de OpenSpec:
- `## ADDED Requirements`
- `## MODIFIED Requirements`
- `## REMOVED Requirements`

Cada requisito debe incluir escenarios verificables con formato `#### Scenario: <nombre>` (`WHEN ... THEN ...`) que luego servirán directamente para QA y casos de uso en navegador.

### 3.3 `design.md`
- Arquitectura técnica alineada con la documentación consultada en `nous-brain` (cita los `rel_path` consultados).
- Modelos a crear/heredar (`_name` / `_inherit`), campos principales, lógica de negocio/ORM, vistas (`<xpath>`), seguridad (`ir.model.access.csv`, record rules, multi-compañía) y componentes OWL si aplica.
- Decisiones técnicas y alternativas descartadas.

### 3.4 `tasks.md`
Checklist ordenado y accionable (`- [ ] ...`) agrupado por fase (estructura/manifest, modelos/seguridad, vistas/OWL, tests automatizados, verificación QA) para que `openspec-odoo-apply` lo ejecute paso a paso sin ambigüedades.

## 4. Cierre de la propuesta
- Resume los archivos creados en `openspec/changes/<change-name>/`.
- Indica los `rel_path` de `nous-brain` consultados y cualquier pregunta abierta antes de pasar a la fase de implementación (`openspec-odoo-apply`).
