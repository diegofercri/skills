# Agentes por fase

La colección genera, para cada proyecto, los agentes de uno de los paquetes de [swarm-forge](https://github.com/unclebob/swarm-forge) más un reviewer común. Cada agente posee unas fases, precarga solo las skills de esas fases y traspasa el trabajo con una nota auditada. La skill `pipeline` los orquesta desde la sesión principal.

## Paquetes

| Paquete | Orden de los agentes |
|---|---|
| 2 | coder, cleaner |
| 4 | specifier, coder, refactorer, architect |
| 6 | specifier, coder, cleaner, architect, hardener, qa |

Los alcances salen de las ramas `two-pack`, `four-pack` y `six-pack` de swarm-forge, parafraseados porque el repositorio no declara licencia. La fase de seguridad es un añadido de esta colección y la hace el rol que endurece en cada paquete. Con el paquete de 6, una tarjeta puede tomar una ruta corta como en la rama `lieutenant`: utilidad, componente o revisión.

`catalog.json` es la fuente de verdad: fases (`activities`) y sus skills, roles por paquete, rutas, detección de stack y skills planificadas. Cada fase tiene su texto en `agents/activities/` y la ley común está en `agents/law.md`. Un agente es la ley común, su posición en el paquete, los bloques de sus fases, el formato de traspaso de `skills/pipeline/references/handoff.md` y su lista de skills.

## Generar los agentes de un proyecto

```sh
python manage.py agents --pack 6 --client claude --client codex --project ../mi-app --dry-run
python manage.py agents --pack 6 --client claude --client codex --project ../mi-app
```

- Escribe `.claude/agents/<rol>.md` y `.codex/agents/<rol>.toml` en el proyecto. OpenCode queda para la sesión piloto.
- El stack se detecta por archivos hasta un nivel de profundidad: `go.mod`, `astro.config.*`, Gradle con Kotlin Multiplatform, `Package.swift` o `*.xcodeproj`, `supabase/config.toml` y `compose.yaml` o `docker-compose.yml`. `--stack go --stack supabase` lo fija y `--stack none` lo desactiva.
- Las skills planificadas (`planned` en `catalog.json`) se omiten y se avisan. Cuando una sesión construye una, se mueve a `skills` y basta con regenerar.
- Cada archivo lleva una marca con su hash. Regenerar actualiza o borra solo agentes generados y sin retocar; un agente editado a mano, o uno que no generó esta herramienta, detiene la operación sin cambiar nada. Cambiar de paquete borra los agentes que ya no tocan.
- Las skills se instalan aparte con `install` para el mismo cliente. Cada agente indica dónde están sus archivos para seguir sus referencias.

## Qué permite restringir cada cliente

| Cliente | Restricción de skills y herramientas | Límite |
|---|---|---|
| Claude Code | `skills:` precarga las de sus fases y `disallowedTools: Agent, Skill` impide invocar otras o lanzar agentes. El reviewer solo tiene `Read, Grep, Glob, Bash` | Lo precargado ocupa contexto desde el inicio |
| Codex | `[[skills.config]]` desactiva las skills del catálogo que no le tocan y `[skills.bundled]` las integradas | Solo admite desactivar. Las rutas son absolutas del home donde instalaste, así que en otra máquina no desactivan nada. El reviewer no puede quedar en solo lectura por agente |

## Correr una tarjeta

En la sesión principal del proyecto, `/pipeline` en Claude Code o `$pipeline` en Codex, con la tarjeta. La skill crea la rama, lanza los agentes en orden, se detiene tras el specifier hasta que apruebas la especificación, comprueba cada auditoría y abre la PR al final. Los umbrales de la ley común, como CRAP de 10 como máximo o matar los mutantes relevantes, solo rigen dentro de la tubería; fuera de ella las skills siguen sin umbrales universales.

## Modelo y esfuerzo

`defaults` en `catalog.json` se copia a cada agente generado. `"claude": {"model": "inherit"}` hereda el modelo de la sesión; también admite `effort` (por ejemplo `"effort": "max"`). En Codex las claves equivalentes son `model` y `model_reasoning_effort`.

Documentación contrastada el 2026-12-13: [subagentes de Claude Code](https://code.claude.com/docs/en/sub-agents), [subagentes de Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents.md) y [agentes de OpenCode](https://opencode.ai/v2/docs/agents/).
