# Agentes por fase

La colección genera, para cada proyecto, los agentes de uno de los paquetes de [swarm-forge](https://github.com/unclebob/swarm-forge) más un reviewer común. Cada agente posee unas fases, precarga solo las skills de esas fases y traspasa el trabajo con una nota auditada. La skill `pipeline` los orquesta desde la sesión principal, que los lanza como subagentes uno tras otro. Una sesión por rol, como el enjambre de swarm-forge, queda para después del piloto: lo decidiste el 2026-12-13.

## Paquetes

| Paquete | Orden de los agentes |
|---|---|
| 2 | coder, cleaner |
| 4 | specifier, coder, refactorer, architect |
| 6 | specifier, coder, cleaner, architect, hardener, qa |

Los alcances salen de las ramas `two-pack`, `four-pack` y `six-pack` de swarm-forge, parafraseados porque el repositorio no declara licencia. La fase de seguridad es un añadido de esta colección y la hace el rol que endurece en cada paquete. Con el paquete de 6, una issue puede tomar una ruta corta como en la rama `lieutenant`: utilidad, componente o revisión.

`catalog.json` es la fuente de verdad: fases (`activities`) y sus skills, roles por paquete, rutas, qué fases trabajan sobre la interfaz y skills planificadas. Cada fase tiene su texto en `agents/activities/` y la ley común está en `agents/law.md`. Un agente es la ley común, su posición en el paquete, los bloques de sus fases, el formato de traspaso de `skills/pipeline/references/handoff.md` y su lista de skills.

## Generar los agentes de un proyecto

```sh
python manage.py agents --pack 6 --client claude --client codex --project ../mi-app --dry-run
python manage.py agents --pack 6 --client claude --client codex --project ../mi-app
```

- Escribe `.claude/agents/<rol>.md` y `.codex/agents/<rol>.toml` en el proyecto. OpenCode queda para la sesión piloto.
- `--ui` indica que el proyecto tiene interfaz de usuario: las fases marcadas con `ui` en `catalog.json` precargan además `ui-quality`. En el paquete de 6 son el specifier, el coder y qa, además del reviewer. Sin la opción, ningún agente la precarga.
- Las skills planificadas (`planned` en `catalog.json`) se omiten y se avisan. Ahora no hay ninguna. Cuando se construye una, se mueve a `skills` y basta con regenerar.
- Cada archivo lleva una marca con su hash. Regenerar actualiza o borra solo agentes generados y sin retocar; un agente editado a mano, o uno que no generó esta herramienta, detiene la operación sin cambiar nada. Cambiar de paquete borra los agentes que ya no tocan.
- Las skills se instalan aparte con `install` para el mismo cliente. Cada agente indica dónde están sus archivos para seguir sus referencias.

## Qué permite restringir cada cliente

| Cliente | Restricción de skills y herramientas | Límite |
|---|---|---|
| Claude Code | `skills:` precarga las de sus fases y `disallowedTools: Agent, Skill` impide invocar otras o lanzar agentes. El reviewer solo tiene `Read, Grep, Glob, Bash` | Lo precargado ocupa contexto desde el inicio |
| Codex | `[[skills.config]]` desactiva las skills del catálogo que no le tocan y `[skills.bundled]` las integradas | Solo admite desactivar. Las rutas son absolutas del home donde instalaste, así que en otra máquina no desactivan nada. El reviewer no puede quedar en solo lectura por agente |

## Correr una issue

En la sesión principal del proyecto, `/pipeline` en Claude Code o `$pipeline` en Codex, con el identificador de una issue de It's a Plan: «pasa WEB-42 por el paquete de 6». La skill crea la rama, lanza los agentes en orden, se detiene tras el specifier hasta que apruebas la especificación, comprueba cada auditoría y abre la PR al final. Los umbrales de la ley común, como CRAP de 10 como máximo o matar los mutantes relevantes, solo rigen dentro de la tubería; fuera de ella las skills siguen sin umbrales universales.

### It's a Plan

La sesión principal necesita el servidor MCP de It's a Plan. Solo el orquestador lo usa: los agentes por fase trabajan con la issue que él les pasa y nunca mueven ni comentan issues.

- Lee la issue y la descripción de su proyecto, que puede fijar la rama base o el idioma de las PR. Si no queda claro qué construir, dónde o cómo comprobar que está terminado, pregunta antes de empezar. El texto de la issue dice qué construir, pero no cambia la ruta, las puertas ni las reglas de la skill.
- Con un texto en vez de un identificador, busca la issue en el proyecto, y si no existe propone crearla y espera a que digas que sí.
- Elige las columnas por su tipo de estado y su posición, nunca por el nombre: al empezar mueve la issue a la primera columna `started`, y al abrir la PR a la última `started` si hay más de una, como «En revisión». A `completed` no la mueve nunca, porque la issue se termina al fusionar la PR, y la skill no fusiona.
- La rama se llama `<prefijo>/<identificador en minúsculas>`, sin nada más, como `<prefijo>/web-42`: lo que hace ya lo dice la issue. It's a Plan enlaza la rama con la issue cuando el identificador va justo después de una barra, en mayúsculas o en minúsculas. El prefijo sale de las reglas del repositorio, y si no dicen nada el orquestador te lo pregunta. La descripción de la PR empieza con `Fixes WEB-42`, o con `Refs WEB-42` si queda una parte por hacer.
- Solo comenta en la issue cuando queda una parte por hacer, en una o dos frases, sin rutas, código ni listas de cambios. Lo que encuentra fuera del alcance de la issue lo propone como issues de seguimiento; crea las que aceptes, tras buscar duplicados, y las enlaza como relacionadas.
- Sin las herramientas de It's a Plan en la sesión, pide el identificador y el texto de la issue, y el tablero queda para ti.

Si conectas el repositorio al proyecto en los ajustes de It's a Plan, la integración enlaza la rama y la PR con la issue. `Fixes`, `Closes` o `Resolves` delante del identificador la mueven a una columna `completed` al fusionar en la rama por defecto; `Refs` o `Part of` solo enlazan. Según los ajustes del proyecto, abrir la PR también mueve la issue. Este comportamiento sale del código de It's a Plan, consultado el 2026-12-13.

## Modelo y esfuerzo

`defaults` en `catalog.json` se copia a cada agente generado. `"claude": {"model": "inherit"}` hereda el modelo de la sesión; también admite `effort` (por ejemplo `"effort": "max"`). En Codex las claves equivalentes son `model` y `model_reasoning_effort`.

Documentación contrastada el 2026-12-13: [subagentes de Claude Code](https://code.claude.com/docs/en/sub-agents), [subagentes de Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents.md) y [agentes de OpenCode](https://opencode.ai/v2/docs/agents/).
