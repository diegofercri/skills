# Fases de desarrollo en It's a Plan

Un workflow de agentes de It's a Plan lleva cada issue por las fases de uno de los paquetes de [swarm-forge](https://github.com/unclebob/swarm-forge): un agente por fase, después un reviewer común y, cuando aceptas la PR, un paso que la integra. `manage.py workflow` genera el archivo que se importa en un proyecto, y la skill `pipeline` tiene las reglas que siguen todos los pasos. Lo elegiste el 2026-12-16, en lugar de los subagentes dentro de una sesión.

## Paquetes

| Paquete | Orden de los pasos |
|---|---|
| 2 | coder, cleaner, reviewer |
| 4 | specifier, coder, refactorer, architect, reviewer |
| 6 | specifier, coder, cleaner, architect, hardener, qa, reviewer |

Los alcances salen de las ramas `two-pack`, `four-pack` y `six-pack` de swarm-forge, parafraseados porque el repositorio no declara licencia. La fase de seguridad es un añadido de esta colección y la hace el rol que endurece en cada paquete. Con el paquete de 6 hay rutas cortas, como en la rama `lieutenant`: utilidad (`utility`), componente (`component`) y revisión (`review`).

`catalog.json` es la fuente de verdad: fases (`activities`) y sus skills, roles por paquete, rutas, qué fases trabajan sobre la interfaz, skills planificadas y los ajustes del workflow (`workflow`). El texto de cada fase está en `skills/pipeline/references/activities/`, y la ley común y las reglas de cada paso, en `skills/pipeline/SKILL.md`.

## El flujo

Sigue la [metodología de desarrollo](https://docs.fercri.dev/doc/metodologia-de-desarrollo-Pps8ZgxgEb), de «Issue → Feature»:

1. **Definir.** Tú y un agente dejáis en la issue qué se construye, dónde y cómo se comprueba, con el comportamiento esperado en Gherkin. Puedes mencionar a un agente en la issue para que te ayude: la skill `testing` explica cómo escribir los escenarios.
2. **Autorizar.** Mueves la issue a «Lista para desarrollo» y arranca el workflow:
   - El primer paso comprueba que la issue está completa, la mueve a la primera columna `started` y crea la rama `<prefijo>/<identificador en minúsculas>`, sin nada más, como `feature/web-42`. El prefijo sale del tipo de cambio según la tabla de la metodología (`feature/`, `bugfix/`, `refactor/` o `chore/`) y la base es `develop`, o `main` en un repositorio de solo Docker Compose. It's a Plan enlaza la rama con la issue porque el identificador va justo después de la barra.
   - Si algo de la issue se puede leer de dos formas o le falta un escenario, el paso lo pregunta en la issue, la devuelve a la columna de la que vino y detiene el workflow. Cuando respondes y la vuelves a marcar, arranca otra ejecución sobre la misma rama.
   - Cada fase trabaja en la rama, hace commit con la línea `By <rol>.`, sube los cambios y responde con su nota de traspaso, que reciben los pasos siguientes.
   - Un paso posterior al coder que encuentra un defecto de comportamiento se lo devuelve al coder, como mucho dos veces por paso y ejecución. El coder y los pasos que le siguen vuelven a correr.
   - La última fase abre la PR contra la base, con el título en Conventional Commits según el prefijo y la descripción empezando por `Fixes WEB-42`, o por `Refs WEB-42` si queda una parte por hacer.
3. **Revisar.** El reviewer revisa con una cuenta de revisión, nunca la del autor. Aprueba, o pide cambios y devuelve el trabajo al coder, que corrige lo que tiene sentido y explica en la PR lo que no. Tras dos rondas sin acuerdo, deja en la issue lo que queda abierto y decides tú.
4. **Aceptar.** Con la aprobación del reviewer y la CI en verde, aceptas la PR y mueves la issue a «Aceptada».
5. **Integrar.** El paso `integrate` hace el squash merge en la base con la cuenta del autor, si el host lo permite. Si falta una aprobación o una comprobación, no fuerza nada: lo dice en la issue y la devuelve a la columna de la que vino. Tras fusionar, mueve la issue a `completed` si It's a Plan no lo ha hecho, porque solo la cierra sola al fusionar en la rama por defecto.

Lo que un paso encuentra fuera del alcance de la issue va en su respuesta como seguimiento; las issues nuevas las creas tú si quieres. Un hotfix o un revert no pasan por este workflow: los decide una persona.

## Generar e importar

```sh
python manage.py workflow --pack 6 > fases-6.json
python manage.py workflow --pack 6 --ui > fases-6.json
python manage.py workflow --pack 6 --route component > fases-6-componente.json
```

- Imprime el archivo de importación de It's a Plan (`itsaplan.agent-workflow`, versión 1) y no escribe nada más.
- `--ui` indica que el proyecto tiene interfaz de usuario: las fases marcadas con `ui` en `catalog.json` cargan además `ui-quality`. En el paquete de 6 son el specifier, el coder, qa y el reviewer.
- `--route` genera una ruta corta del paquete. Si importas varias en un proyecto, cada una necesita su propia señal de arranque.
- Las skills planificadas (`planned` en `catalog.json`) se omiten y se avisan por la salida de errores. Ahora no hay ninguna.
- Para importarlo, un agente con el MCP de It's a Plan llama a `import_agent_workflow` con el contenido del archivo y la clave del proyecto. Llega apagado y sin agentes.
- Los dos disparadores buscan sus columnas por nombre: «Lista para desarrollo», de tipo `unstarted`, y «Aceptada», de tipo `started` y después de «En revisión». Si el proyecto no las tiene, créalas o elige en cada disparador la columna que haga ese papel. Los nombres están en `workflow.columns` de `catalog.json`.
- Asigna a cada paso su agente y activa el workflow. Una nota en el lienzo lo recuerda.

## Los agentes

- Uno externo por rol (Settings, AI agents, de tipo External), servido por `@itsaplan/runner` en la máquina donde están el repositorio y las skills. El runner le pasa la tarea del paso a Claude Code, Codex u otro cliente.
- Las fases y `integrate` trabajan con la cuenta del autor, como `claude`. El reviewer usa una cuenta de revisión de solo lectura, por defecto la del otro agente: `codex-reviewer` si las fases son de Claude. `integrate` va con el agente del coder.
- En la carpeta de trabajo de cada agente (`cwd`) van un clon del repositorio y el `.mcp.json` de It's a Plan, que el runner completa con la clave de cada agente.
- Las skills se instalan con `manage.py install` para el cliente que use el runner. Cada paso carga `pipeline` y las skills de sus fases, y ninguna más. Es una instrucción de la tarea, no una restricción del cliente.
- El runner no crea worktrees y cada agente tiene una sola carpeta, así que el disparador de «Lista para desarrollo» admite una ejecución a la vez (`workflow.concurrent_runs`).
- Modelo y esfuerzo van en los `args` de cada agente del runner, por ejemplo `["--model", "opus"]`.
- Las tareas de los pasos solo dicen el rol, su lugar en el paquete, sus fases y sus skills. Las reglas viven en la skill: cambiarlas solo exige reinstalar. Regenerar e importar de nuevo hace falta solo si cambian los paquetes, los roles o los ajustes del workflow.

## Pendiente del piloto

- Que un paso corra con un agente externo del runner. Las herramientas de It's a Plan aceptan cualquier agente del proyecto, pero el motor de workflows no está en su código abierto, donde solo aparece como vista previa de It's a Plan Pro. Tu instancia sí lo tiene.
- Que la importación acepte pasos sin agente y empareje las columnas por nombre.
- Qué hace It's a Plan con una issue marcada mientras corre otra ejecución: si la encola o la descarta.
- Que el límite de devoluciones se cuente en el paso que devuelve (`maxReturns`).
- En Gitea: las cuentas de revisión, la protección de `develop` y la fusión con la cuenta del autor.

Fuentes contrastadas el 2026-12-16: las herramientas de workflows del MCP de It's a Plan en tu instancia, el README de `@itsaplan/runner` y la integración Git de It's a Plan en el commit 04b05d5, y la metodología de desarrollo en su versión del 2026-12-12.
