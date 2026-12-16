# Validación

Cada ejecución queda con su fecha. La más reciente va primero.

## 2026-12-16: workflows de It's a Plan

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13. Rama `agentes-por-fase`.

Elegiste que cada fase sea un paso de un workflow de agentes de It's a Plan. `manage.py workflow` sustituye a `manage.py agents`: imprime el archivo de importación de un paquete, con un disparador en «Lista para desarrollo», un paso por rol, el reviewer y un segundo disparador en «Aceptada» para integrar. La ley común y los textos de las fases pasan a la skill `pipeline`, que ya no orquesta: da las reglas de cada paso. La rama sigue la tabla de la metodología.

### Resultados ejecutados

- `python manage.py validate`: ocho skills y ninguna planificada. Los textos de las fases están ahora en `skills/pipeline/references/activities/`.
- `python -m unittest discover -s tests -v`: **45 tests** en verde con Python 3.11, 3.12 y 3.13. Los 19 de los agentes dan paso a 15 del workflow: alcance de los roles, cadena de pasos, devoluciones al coder con `maxReturns` 2, disparadores por nombre de columna, contenido de las tareas, skills por paso, `--ui`, skills planificadas, rutas, límites de It's a Plan, salida determinista, errores del catálogo y CLI.
- `ast.parse(..., feature_version=(3, 10))` acepta `manage.py` y los tests.
- `manage.py workflow` con los paquetes 2, 4 y 6, con `--ui` y con las tres rutas del paquete de 6: JSON válido de 6,5 a 13 KB, con tareas de 1,3 KB como mucho.
- Home aislado: `install`, `check` y `uninstall` con `--client all` sin errores.
- Ninguna secuencia de seis palabras de la skill `pipeline`, sus fases, `docs/PIPELINE.md` y las tareas generadas coincide con swarm-forge, salvo su URL, ni con el README del runner, la guía del MCP de It's a Plan o las descripciones de sus herramientas de workflows. El resumen de `qa-script` en `catalog.json` se reescribió porque compartía una con un prompt de la rama `lieutenant`.
- It's a Plan, solo lectura: `list_agent_workflows` responde en FORMRELAY con una lista vacía, el proyecto tiene permisos de `agent_workflows` y sus columnas siguen siendo Backlog, Por hacer, En curso, En revisión, Hecho y Cancelado. No se creó ni importó ningún workflow ni agente.
- Código de It's a Plan en el commit 04b05d5: la fusión solo cierra issues en la rama por defecto, el enlace de ramas no cambia y el runner admite varios agentes, cada uno con su `cwd`, sus `args` y una ejecución a la vez. El motor de workflows no está en el código abierto, donde la sección aparece como vista previa de It's a Plan Pro.

### Límites y comprobaciones pendientes

- El archivo sigue el esquema de `import_agent_workflow`, pero no se ha importado nunca: falta ver si acepta pasos sin agente.
- Sin comprobar: que un paso corra con un agente externo del runner, qué hace It's a Plan con una segunda issue mientras corre otra con `maxConcurrentRuns` 1 y en qué paso cuenta las devoluciones.
- `tests/behavior-cases.json` cambia los siete casos del orquestador por siete de pasos del workflow y adapta el de su límite con la programación normal. Siguen siendo 26 casos y una comprobación editorial.

## 2026-12-14: rama con el identificador

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13. Rama `agentes-por-fase`.

La rama de cada issue pasa a ser `<prefijo>/<identificador en minúsculas>`, sin descripción, con el prefijo de las reglas del repositorio o el que dé el usuario.

### Resultados ejecutados

- It's a Plan, en `apps/api/src/modules/git/magic-words.ts` de su rama `main` en fb997d8: el identificador de una rama se busca sin distinguir mayúsculas, al principio del nombre o justo después de una barra y seguido del final, `-`, `_` o `/`, y la clave pasa a mayúsculas antes de buscar la issue. Las palabras de la descripción de la PR tampoco distinguen mayúsculas.
- `python manage.py validate` sin errores y **47 tests** en verde con Python 3.11, 3.12 y 3.13.

### Límites y comprobaciones pendientes

- No se comprobó qué versión tiene la instancia de It's a Plan del usuario ni se creó ninguna rama: el enlace se verá en el piloto.

## 2026-12-14: ui-quality con --ui

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13. Rama `agentes-por-fase`.

`manage.py agents` ya no mira los archivos del proyecto. `--ui` indica que el proyecto tiene interfaz de usuario, y entonces las fases marcadas con `ui` en `catalog.json` precargan `ui-quality`; sin la opción no la precarga ningún agente. `catalog.json` no tiene skills planificadas.

### Resultados ejecutados

- `python manage.py validate`: ocho skills y ninguna planificada.
- `python -m unittest discover -s tests -v`: **47 tests** en verde con Python 3.11, 3.12 y 3.13. Uno comprueba que `ui-quality` solo se precarga con `--ui` y en las fases con interfaz; otro declara una skill planificada ficticia y comprueba que se omite y se avisa.
- `manage.py agents --pack 6 --client claude --client codex` en un proyecto de prueba: sin `--ui`, ningún agente precarga `ui-quality`; con `--ui`, la precargan el specifier, el coder, qa y el reviewer, igual en Claude que en Codex. Los 7 TOML de Codex se parsean con `tomllib`.
- Home aislado: `install`, `check` y `uninstall` con `--client all` sin errores; las ocho skills llegan a los tres clientes.
- Ninguna secuencia de seis palabras de las skills propias ni de `agents/` coincide con swarm-forge. `metric-tools.md` solo comparte URLs con los README de crapper, dryer y mutator, y la parte web de `ui-quality` solo comparte con los archivos de antislop URLs de WCAG y la cadena del viewport.
- `tests/behavior-cases.json` queda con 26 casos.

### Límites y comprobaciones pendientes

- crapper, dryer y mutator siguen sin ejecutarse: el modo de permisos de la sesión bloqueó su lanzador, que crea un entorno virtual e instala dependencias. Lo que dice `metric-tools.md` sale de su código y de sus README en los commits de `sources.json`. Queda para el piloto.

## 2026-12-13: descripciones en YAML plano

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13, y PyYAML 6.0.3 solo para contrastar. Rama `agentes-por-fase`.

### Resultados ejecutados

- `python manage.py validate` rechaza ahora una descripción que YAML no leería tal cual: con `": "` o `" #"`, con un indicador al principio o con dos puntos al final. La regla coincide con PyYAML en las descripciones del catálogo y en once casos límite, entre ellos la descripción antigua de `ui-quality`, que PyYAML rechazaba con «mapping values are not allowed here» por los dos puntos de «apps: view states» y se reescribió sin ellos.
- `python -m unittest discover -s tests -v`: **49 tests** en verde con Python 3.11, 3.12 y 3.13; el nuevo comprueba esa regla.
- mutator, en `src/mutator/workers.py` del commit de `sources.json`: cada worker copia el archivo mutado y los módulos JavaScript y TypeScript que lo importan, directa o indirectamente, y enlaza el resto al proyecto. Por eso un componente `.vue` o `.svelte` carga el módulo sin mutar. `metric-tools.md` lo recoge.

### Límites y comprobaciones pendientes

- mutator sigue sin ejecutarse: lo anterior sale de su código. Queda para el piloto.

## 2026-12-13: parte web de ui-quality

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13, Node.js 22.23.5 y npm 10.9.9. Las pruebas corrieron en un sitio mínimo escrito a mano en un directorio temporal fuera del repositorio.

### Resultados ejecutados

- Playwright 1.66.0 contra ese sitio servido en local: 5 de 5 en verde, entre ellos el foco con teclado, axe con las etiquetas WCAG A y AA, `wcag22aa` incluida, sin violaciones, y reflow a 320 px sin desbordamiento.

### Límites y comprobaciones pendientes

- Playwright usó el Chrome for Testing 158 del sistema con `channel: 'chrome'`, porque el Chromium que espera Playwright 1.66 no estaba descargado. `npx playwright install --with-deps` no se ejecutó.
- Las comprobaciones de `web.md` que axe no cubre, como estados, diálogos, `forced-colors` y zonas seguras, salen de WCAG, APG, MDN y web.dev, sin lector de pantalla ni dispositivo real.
- `tests/behavior-cases.json` suma un escenario de la parte web de `ui-quality` como comprobación editorial.

## 2026-12-13: issues de It's a Plan en el pipeline

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13. Rama `agentes-por-fase`.

### Resultados ejecutados

- «Tarjeta» y «card» pasan a «issue» en skills, agentes, `catalog.json`, `manage.py`, README y docs. `archive/` y las entradas anteriores de este registro no cambian, y fuera de ellos no queda ninguna aparición.
- `python manage.py validate` sin errores.
- `python -m unittest discover -s tests -v`: **48 tests** en verde con Python 3.11, 3.12 y 3.13.
- `manage.py agents --pack 6 --client claude --client codex` en un proyecto de prueba: ningún agente menciona «card», la ley común dice que solo el orquestador usa el tracker, el specifier escribe `spec/WEB-42.md` y el traspaso lleva `Issue: <identifier> <title>`. Los 7 TOML de Codex se parsean con `tomllib`.
- It's a Plan, solo lectura con su MCP: `get_project` devuelve las columnas con `stateType` y `position` (FORMRELAY tiene dos `started`, «En curso» y «En revisión»), `get_issue_by_number` lee una issue por clave y número, y `list_project_repositories` devuelve una lista vacía en FORMRELAY. No se movió, creó ni comentó ninguna issue.
- Integración Git de It's a Plan, leída en su código y sus tests (`apps/api/src/modules/git`): una palabra de cierre (`fixes`, `closes`, `resolves`, `implements` y sus variantes) delante del identificador enlaza la PR y mueve la issue a `completed` al fusionar en la rama por defecto; `refs` o `part of` solo enlazan; `skip` o `ignore` anulan el identificador; con una palabra de cierre y otra que solo enlaza, cuenta el cierre; el identificador sin palabra delante no hace nada. En una rama, el identificador justo después de una `/` la enlaza. Una PR que no es borrador mueve la issue al abrirse solo si los ajustes del proyecto fijan esa columna.
- Ninguna secuencia de seis palabras del pipeline, la ley común y las fases coincide con swarm-forge, salvo su URL, ni con la guía del servidor MCP de It's a Plan.

### Límites y comprobaciones pendientes

- Ningún paso del tablero se ejecutó: mover, comentar o crear issues queda para el piloto, sobre una issue real que elijas.
- La integración Git no se probó: FORMRELAY no tiene su repositorio conectado, y el comportamiento sale de la rama `main` de It's a Plan, sin comprobar que tu instancia tenga esa versión.
- `tests/behavior-cases.json` suma cuatro escenarios de `pipeline` con It's a Plan, 31 en total, como comprobación editorial.

## 2026-12-13: criterio por fase

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13. Rama `agentes-por-fase`.

### Resultados ejecutados

- `python manage.py validate`: ocho skills. Los enlaces relativos de `security` y `ui-quality` resuelven, y ningún Markdown de `skills/` ni de `agents/` tiene guiones largos ni marcadores de delegación propios de un cliente.
- `python -m unittest discover -s tests -v`: **48 tests** en verde con Python 3.11, 3.12 y 3.13. Son los 42 anteriores, dos de ellos actualizados porque `security` y `ui-quality` ya existen, más dos del instalador (una copia local de security-audit detiene la instalación y las cachés de bytecode no se instalan) y cuatro de `skills/ui-quality/scripts/contrast.py` (21:1, 4.478:1 y 4.542:1 sobre blanco, umbrales sin redondear y entradas inválidas).
- `skills/security` parte del `skills/security-audit` de Cloudflare en el commit c1c8a8c, idéntico byte a byte al zip subido. Los únicos cambios son los que enumera `NOTICE.md`.
- Home aislado: `install`, `check` y `uninstall` con `--client all` sin errores; las ocho skills llegan a los tres clientes, `security` con su `LICENSE`.
- `manage.py agents --pack 6` en un proyecto de prueba con interfaz de usuario: el hardener precarga testing, code-quality y security, y el specifier, el coder, qa y el reviewer suman ui-quality. Los 7 TOML de Codex se parsean con `tomllib`.
- Ninguna secuencia de seis palabras de `agents/` ni de las skills propias coincide con los prompts de las ramas de swarm-forge.

### Límites y comprobaciones pendientes

- Los validadores `.cjs` de `security` y sus tests no se ejecutaron en esta pasada: solo intervienen en la auditoría completa y llegan sin cambios desde el commit c1c8a8c.
- Las cifras de `ui-quality` se contrastaron el 2026-12-13 con WCAG 2.2, la guía de accesibilidad de Android y las Human Interface Guidelines de Apple. Falta probarlas con lectores de pantalla en la sesión piloto.
- Sigue sin abrirse una sesión real de Claude Code o Codex con los agentes.
- `tests/behavior-cases.json` suma dos escenarios de `security` y dos de `ui-quality`, 21 en total, como comprobación editorial.

## 2026-12-13: agentes por fase

Entorno: Linux, en el contenedor de una sesión de Claude Code, con Python 3.11, 3.12 y 3.13. Rama `agentes-por-fase`.

### Resultados ejecutados

- `python manage.py validate`: seis skills, con `security` y `ui-quality` planificadas en `catalog.json`, paquetes 2, 4 y 6, metadatos portables y referencias resueltas. El validador recorre también `agents/` y rechaza el guion largo.
- `python -m unittest discover -s tests -v`: **42 tests** en verde con Python 3.11, 3.12 y 3.13. Son los 23 anteriores más 19 de `tests/test_agents.py`: alcance de cada rol en los tres paquetes, skills precargadas por rol y UI, TOML de Codex válido, contenido del prompt, idempotencia, cambio de paquete, edición a mano, archivos ajenos, CRLF, errores del catálogo y CLI. Es la primera ejecución de la suite en Linux.
- Python 3.10 no está instalado en el entorno. `ast.parse(..., feature_version=(3, 10))` acepta `manage.py` y los tests: es una comprobación aproximada de la gramática, no una ejecución. El test que parsea TOML se salta en 3.10 porque `tomllib` llegó en 3.11.
- Home aislado (`--home`): `install`, `check` y `uninstall` con `--client all` terminan sin errores. `pipeline` se instala para Claude, Codex y OpenCode, y tras desinstalar no queda ninguna skill en el home.
- `manage.py agents --client claude --client codex` en un proyecto de prueba: avisa de que `security` sigue planificada y genera 7 agentes de Claude y 7 de Codex para el paquete de 6. Los 7 TOML se parsean con `tomllib`. Repetir no produce cambios. Pasar al paquete de 2 borra los 4 roles que sobran en cada cliente. Una edición a mano en `coder.md` detiene la escritura con error. Un agente ajeno (`mine.md`) se conserva al pasar al paquete de 4.

### Límites y comprobaciones pendientes

- Claude Code 2.1.346 está en el PATH del entorno, pero no se abrió ninguna sesión de modelo con los agentes generados, ni de Claude Code ni de Codex. Queda comprobar que cada cliente los descubre, precarga las skills del rol y aplica sus restricciones: `disallowedTools: Agent, Skill` en Claude y las skills desactivadas por ruta en Codex. Es el objetivo de la sesión piloto.
- Codex no está instalado en el entorno, así que `tests/smoke_codex.py` no se ejecutó en esta pasada.
- Codex desactiva skills con rutas absolutas en `[[skills.config]]`, calculadas con el home que recibe `manage.py agents`. Si el home cambia, hay que regenerar los agentes.
- OpenCode todavía no tiene generación de agentes: `manage.py agents --client opencode` se rechaza con un mensaje.
- macOS sigue sin una ejecución declarada.
- `tests/behavior-cases.json` suma cuatro escenarios de `pipeline` y de su límite con la programación normal, 17 en total. Siguen siendo una comprobación editorial, no ejecuciones de modelo.

No se ha instalado ninguna skill ni generado ningún agente en el home real del usuario.

## 2026-10-29: catálogo inicial

Entorno ejecutado: Windows, Python 3.12.14 del runtime local de Codex.

### Resultados ejecutados

- `python manage.py validate`: cinco skills, metadatos y referencias relativos válidos, sin dependencias antiguas o instrucciones exclusivas de un cliente.
- `python -m unittest discover -s tests -v`: **23 tests**, incluyendo instalación repetida, copias idénticas, vista previa sin escrituras, actualización de contenido/referencias, desinstalación parcial, preservación byte a byte de preferencias ajenas, conflictos, enlaces, rutas con espacios, recuperación ante fallo intermedio y protección ante cambios posteriores a la comprobación inicial.
- `tests/smoke_codex.py`: **Codex CLI 0.165.0** abrió su app-server en un home temporal y respondió a `skills/list`: una entrada para cada skill, cero errores. No se inició ningún turno de modelo. Se comprobó descubrimiento y parseo real, no la calidad de respuestas del modelo.
- Respaldo: **47 archivos, 385275 bytes** originales, comprimidos y verificados individualmente por SHA256. ZIP y manifiesto en `archive/`; las diez carpetas también están disponibles para consulta en `archive/legacy-source/`.

El validador externo `skill-creator/scripts/quick_validate.py` se intentó ejecutar, pero requiere PyYAML, ausente en el runtime. No se ha presentado ese intento como aprobado. El validador propio no necesita paquetes y Codex ha parseado los cinco manifiestos reales.

### Revisión de comportamiento

`tests/behavior-cases.json` contiene 13 escenarios de aceptación y sus resultados esperados. Las descripciones y procedimientos se revisaron contra estos casos: alcance, elección del procedimiento, exclusión de UI/prosa, preservación de comentarios útiles, revisión sin editar y deduplicación entre pasadas.

Esta es una comprobación editorial; no son 13 ejecuciones de modelo ni una medición de precisión del selector. Para evaluar comportamiento, usar una copia desechable de un proyecto, ejecutar cada prompt en una sesión nueva y guardar: cliente/versión/modelo, skills cargadas, respuesta, cambios de archivos y resultado frente al criterio. Una revisión debe dejar el código intacto. El caso Thermos debe producir un único hallazgo por causa/remedio.

### Límites y comprobaciones pendientes

- Claude Code y OpenCode no estaban disponibles en PATH ni en las ubicaciones de ejecutables comprobadas. Sus rutas y capacidades se contrastaron con documentación oficial; queda comprobar descubrimiento y carga en sesiones reales.
- En OpenCode, ejecutar `python /ruta/manage.py run-opencode -- debug skill` tras instalar: verificar un nombre por skill. El lanzador desactiva descubrimiento externo también para otras skills de `.claude`/`.agents`; usar rutas nativas para las skills de proyecto necesarias.
- En Claude, iniciar una sesión nueva y verificar el menú de skills y `/review`. En Codex, el smoke test ya verificó descubrimiento; queda evaluar la selección contextual y el uso de referencias durante tareas reales.
- Los tests se ejecutaron en Windows. La implementación usa Python estándar y rutas portables, pero no se ha declarado una ejecución en Linux/macOS. Repetir la misma suite allí antes de dar soporte validado a esos sistemas.
- El control de conflictos cubre las rutas globales estándar. No inspecciona automáticamente todos tus proyectos ni plugins instalados; sus homónimos deben comprobarse en el catálogo real del cliente.
- Los commits inmutables de las fuentes remotas nuevas no pudieron recuperarse. `sources.json` identifica URLs, fecha de lectura y esta limitación; no se inventan SHAs. Las licencias verificadas y los avisos pendientes figuran en `NOTICE.md`.

No se ha instalado, desinstalado ni actualizado ninguna skill en el home real del usuario.
