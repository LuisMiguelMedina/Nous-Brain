# Nous-Brain

Cerebro privado personal (0 tokens externos) para que tus agentes y skills consulten tus propios manuales, estilos de trabajo y conocimiento por áreas aisladas.

## Características

- **Aislamiento estricto por área**: cada subcarpeta dentro de `knowledge/<area>/` tiene su propio índice FTS5 + colección vectorial en Qdrant (`brain_<area>`).
- **0 tokens externos**: indexación y búsqueda híbrida usando SQLite FTS5 + embeddings locales (`fastembed` con `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`) en Docker.
- **Tokens con permisos por área (`BRAIN_SCOPED_TOKENS`)**: usa un token limitado (ej. solo `odoo_patrones`) en tus agentes de trabajo sin exponer tus áreas personales.
- **API REST + Endpoint MCP (`/mcp`)**: listo para conectar desde Antigravity, Cursor o scripts mediante tus propias Skills (`skills/nous-brain-template/SKILL.md`).

## Arranque rápido con Docker

```bash
cp .env.example .env
# Edita .env con tus tokens privados
docker compose up -d --build
```

## Estructura de conocimiento

Coloca tus archivos `.md`, `.txt`, `.rst`, `.json`, `.yaml` o `.pdf` dentro de carpetas por área:

```text
knowledge/
├── odoo_patrones/
├── arquitectura_backend/
└── devops_docker/
```

El servicio sincroniza automáticamente cada 30 minutos (`BRAIN_SYNC_INTERVAL_SECONDS=1800`) solo archivos nuevos, modificados o eliminados (por hash SHA-256).

## Conectar desde Skills

Copia `skills/nous-brain-template/SKILL.md` a tu carpeta personal de skills (`~/.gemini/antigravity/skills/<tu-skill>/SKILL.md`) y apunta `area` a la carpeta que quieras consultar.
