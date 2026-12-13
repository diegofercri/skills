# Validación

Cada ejecución queda con su fecha. La más reciente va primero.

## 2026-12-13: criterio por fase

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13. Rama `agentes-por-fase`, sesión 2.

### Resultados ejecutados

- `python manage.py validate`: ocho skills y seis planificadas. Los enlaces relativos de `security` y `ui-quality` resuelven, y ningún Markdown de `skills/` ni de `agents/` tiene guiones largos ni marcadores de delegación propios de un cliente.
- `python -m unittest discover -s tests -v`: **48 tests** en verde con Python 3.11, 3.12 y 3.13. Son los 42 anteriores, dos de ellos actualizados porque `security` y `ui-quality` ya existen, más dos del instalador (una copia local de security-audit detiene la instalación y las cachés de bytecode no se instalan) y cuatro de `skills/ui-quality/scripts/contrast.py` (21:1, 4.478:1 y 4.542:1 sobre blanco, umbrales sin redondear y entradas inválidas).
- `skills/security` parte del `skills/security-audit` de Cloudflare en el commit c1c8a8c, idéntico byte a byte al zip subido. Los únicos cambios son los que enumera `NOTICE.md`.
- Home aislado: `install`, `check` y `uninstall` con `--client all` sin errores; las ocho skills llegan a los tres clientes, `security` con su `LICENSE`.
- `manage.py agents --pack 6` en un proyecto con `astro.config.mjs`: el hardener precarga testing, code-quality y security; el specifier, el coder, qa y el reviewer suman ui-quality; astro sigue planificada y se avisa. Los 7 TOML de Codex se parsean con `tomllib`.
- Ninguna secuencia de seis palabras de `agents/` ni de las skills propias coincide con los prompts de las ramas de swarm-forge.

### Límites y comprobaciones pendientes

- Los validadores `.cjs` de `security` y sus tests no se ejecutaron en esta pasada: solo intervienen en la auditoría completa y llegan sin cambios desde el commit c1c8a8c.
- Las cifras de `ui-quality` se contrastaron el 2026-12-13 con WCAG 2.2, la guía de accesibilidad de Android y las Human Interface Guidelines de Apple. Falta probarlas con lectores de pantalla en la sesión piloto.
- Sigue sin abrirse una sesión real de Claude Code o Codex con los agentes.
- `tests/behavior-cases.json` suma dos escenarios de `security` y dos de `ui-quality`, 21 en total, como comprobación editorial.

## 2026-12-13: agentes por fase

Entorno: Linux, en el contenedor de una sesión de Claude Code, con Python 3.11, 3.12 y 3.13. Rama `agentes-por-fase`.

### Resultados ejecutados

- `python manage.py validate`: seis skills y ocho planificadas en `catalog.json`, paquetes 2, 4 y 6, metadatos portables y referencias resueltas. El validador recorre también `agents/` y rechaza el guion largo.
- `python -m unittest discover -s tests -v`: **42 tests** en verde con Python 3.11, 3.12 y 3.13. Son los 23 anteriores más 19 de `tests/test_agents.py`: alcance de cada rol en los tres paquetes, skills precargadas por rol, stack y UI, TOML de Codex válido, contenido del prompt, idempotencia, cambio de paquete, edición a mano, archivos ajenos, CRLF, detección de stacks, errores del catálogo y CLI. Es la primera ejecución de la suite en Linux.
- Python 3.10 no está instalado en el entorno. `ast.parse(..., feature_version=(3, 10))` acepta `manage.py` y los tests: es una comprobación aproximada de la gramática, no una ejecución. El test que parsea TOML se salta en 3.10 porque `tomllib` llegó en 3.11.
- Home aislado (`--home`): `install`, `check` y `uninstall` con `--client all` terminan sin errores. `pipeline` se instala para Claude, Codex y OpenCode, y tras desinstalar no queda ninguna skill en el home.
- `manage.py agents --client claude --client codex` en un proyecto de prueba con `go.mod`, `supabase/config.toml` y `compose.yaml`: detecta go, supabase y compose, avisa de que esas skills y `security` siguen planificadas y genera 7 agentes de Claude y 7 de Codex para el paquete de 6. Los 7 TOML se parsean con `tomllib`. Repetir no produce cambios. Pasar al paquete de 2 borra los 4 roles que sobran en cada cliente. Una edición a mano en `coder.md` detiene la escritura con error. Un agente ajeno (`mine.md`) se conserva al pasar al paquete de 4.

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
