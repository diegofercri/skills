# Validación

Cada ejecución queda con su fecha. La más reciente va primero.

## 2026-12-14: sin skills de stack

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13. Rama `agentes-por-fase`.

Las skills de stack daban por hechas las herramientas de cada tecnología sin haberlas preguntado, así que salen del catálogo hasta definirlas con el usuario. go, supabase, compose, astro, kmp y swift dejan `skills/` y pasan a `planned` en `catalog.json`, que conserva su detección. Con ellas salen sus fuentes, sus líneas de NOTICE y CONSOLIDATION y sus doce casos de comportamiento. La ley común y las skills comunes ya no remiten a una skill de stack: piden las herramientas del proyecto, o crapper, dryer y mutator donde leen su lenguaje. `ui-quality/references/web.md` se queda, porque es parte de ui-quality. El trabajo retirado sigue en los commits 55424c9, 68a1ae4 y 5e053a7.

### Resultados ejecutados

- `python manage.py validate`: ocho skills y seis planificadas.
- `python -m unittest discover -s tests -v`: **50 tests** en verde con Python 3.11, 3.12 y 3.13.
- `manage.py agents --pack 6 --client claude --client codex` en un proyecto con `go.mod` y `web/astro.config.mjs`: detecta go y astro, avisa de que sus skills están planificadas y cada agente lo dice en su prompt. Los 7 TOML de Codex se parsean con `tomllib`.
- Home aislado: `install`, `check` y `uninstall` con `--client all` sin errores; las ocho skills llegan a los tres clientes.
- `tests/behavior-cases.json` queda con 26 casos.

## 2026-12-13: skills móviles (kmp y swift)

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13 y OpenJDK 21.0.13. Rama `skills-movil`, sobre `agentes-por-fase` en a5b68f6, sesión 5. Las pruebas de KMP corrieron en un proyecto mínimo escrito a mano en un directorio temporal fuera del repositorio: Gradle 9.9.4, Kotlin 2.5.0 y un módulo `shared` con solo el target `jvm()`, con el plugin aplicado por alias del catálogo de versiones.

### Resultados ejecutados

- `python manage.py validate`: catorce skills y ninguna planificada; las descripciones de `kmp` y `swift` cumplen la regla de YAML plano.
- `python -m unittest discover -s tests -v`: **50 tests** en verde con Python 3.11, 3.12 y 3.13. El nuevo cubre un fallo de detección: la búsqueda de `multiplatform` en `build.gradle.kts` distinguía mayúsculas, así que `alias(libs.plugins.kotlinMultiplatform)` daba «Stacks: none». `detect_stacks` ya no las distingue; `kmp` es el único stack con `contains`.
- `allTests` corre 7 tests en 4 clases de `commonTest`, todos en verde: unitarios, de aceptación y de propiedades con kotest-property 6.2.7 y kotlinx-coroutines-test 1.11.0, sobre JUnit 4 en la JVM. `--tests '*PropertyTest'` corre solo las dos clases de propiedades. `checkAll(PropTestConfig(seed = 42), ...)` compila con un aviso de opt-in de `@ExperimentalKotest`.
- Kover 0.9.11: `koverXmlReport` y `koverHtmlReport` escriben en `shared/build/reports/kover/`. El XML da contadores INSTRUCTION, BRANCH y LINE por método, sin números de línea; la clase de un archivo de plataforma sale como `Platform_jvmKt` y los constructores como `<init>`.
- detekt 1.23.8: la tarea `detekt` del plugin da NO-SOURCE en el módulo multiplataforma hasta añadir `source.setFrom("src")`. La CLI con una configuración que solo activa `CyclomaticComplexMethod` aplica solo esa regla, informa desde el umbral incluido (umbral 6 lista una función de complejidad 6, umbral 7 no) y termina con 2 si hay hallazgos. Con `--build-upon-default-config` saltan además reglas por defecto como `MagicNumber`. El CRAP de `references/measures.md` se calculó a mano cruzando esa lista con el contador LINE de Kover.
- PMD 7.30.0, CPD con `--language kotlin`: con `--minimum-tokens 30` encuentra la copia plantada, 5 líneas y 37 tokens, y termina con 4; con 100 no encuentra nada y termina con 0. La copia tiene 9 líneas, pero un parámetro renombrado corta la coincidencia, y `--ignore-identifiers` y `--ignore-literals` no cambian el resultado en Kotlin.
- PIT 1.30.2 por línea de comandos, en la tarea `JavaExec` de `references/measures.md`: 20 mutantes, 18 muertos, 2 sin cobertura y ningún superviviente. Con `-PpitestTargets='demo.Pricing*'`, 10 de 10 muertos. Sin `--targetTests`, PIT solo corría los tests que encajan con `--targetClasses`. gradle-pitest-plugin no se puede aplicar, porque el plugin de Kotlin Multiplatform rechaza el plugin `java` que necesita («'java' Plugin Incompatible»), y `--historyInputLocation` se detiene con «no history plugin has been installed».
- ktlint 1.8.0 sobre una copia de las fuentes: el lint termina con 1 y resume las reglas incumplidas; `--format` corrige todas, y el lint siguiente termina con 0.
- Dependencias: `dependencyLocking { lockAllConfigurations() }` y `./gradlew :shared:dependencies --write-locks` escriben `shared/gradle.lockfile` (140 líneas). Con una versión menor en el catálogo, Gradle resolvió la bloqueada sin fallar. `./gradlew --write-verification-metadata sha256 help` escribe `gradle/verification-metadata.xml` con 158 componentes. La última ejecución de tests, Kover, detekt y PIT pasa con los dos archivos en su sitio.
- Home aislado: `install`, `check` y `uninstall` con `--client all` sin errores; las catorce skills llegan a los tres clientes, y `uninstall` solo deja el estado del instalador.
- `manage.py agents --pack 6 --client claude --client codex` en cuatro proyectos de prueba: el plugin por alias da `kmp`, `Package.swift` da `swift`, un módulo con `kotlin("multiplatform")` junto a `iosApp/iosApp.xcodeproj` da los dos, y un Gradle con `kotlin("jvm")` no da ninguno. Coder, cleaner, architect, hardener, qa y reviewer cargan los stacks detectados, igual en Claude que en Codex, y el specifier ninguno. Los 7 TOML de Codex de cada proyecto se parsean con `tomllib`.
- Las secuencias de seis palabras que las páginas nuevas comparten con los README de PropertyBased, swift-format, SwiftLint, PIT, crapper, dryer y mutator y con la documentación de SwiftPM son comandos, rutas y la declaración del paquete. Tres frases de `swift` que repetían los README de dryer y mutator se reescribieron.

### Límites y comprobaciones pendientes

- No se construyó ningún target de Android, iOS ni Kotlin/Native: el proxy del entorno respondió 403 a download.jetbrains.com, de donde Kotlin/Native descarga su toolchain, y no había SDK de Android. `iosSimulatorArm64Test`, `connectedAndroidTest`, Android Lint, la configuración de seguridad de red, `enableAccessibilityChecks()` y los Compose UI tests salen de la documentación.
- Nada de `swift` se ejecutó: download.swift.org respondió 403, así que no hubo toolchain de Swift, y Xcode y el simulador necesitan macOS. Lo que dice la skill sale del código de SwiftPM 6.4.3, swift-format, SwiftLint y PropertyBased 2.1, de la documentación de Swift y de Apple, y del código de crapper, dryer y mutator en los commits de `sources.json`. Queda para un piloto en un Mac: `swift test` con cobertura, la receta de `xccov`, crapper, dryer y mutator sobre Swift, swift-format, SwiftLint y la auditoría de accesibilidad.
- crapper, dryer y mutator no leen Kotlin: no tienen `.kt` en sus tablas de extensiones. La skill `kmp` usa detekt, Kover, CPD y PIT en su lugar, y no hay herramienta que calcule el CRAP de Kotlin de una vez.
- Maestro, OSV-Scanner y `pitest-junit5-plugin` no se instalaron; sus comandos y opciones salen de su documentación y, en el caso del plugin, de Maven Central (1.2.3).
- `tests/behavior-cases.json` suma dos escenarios de `kmp` y dos de `swift`, 38 en total, como comprobación editorial.

## 2026-12-13: integración de la rama web

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13, y PyYAML 6.0.3 solo para contrastar. `agentes-por-fase` avanza sin fusión hasta `skills-web` en 68a1ae4.

### Resultados ejecutados

- `python manage.py validate`: doce skills y dos planificadas (kmp y swift). Ahora también rechaza una descripción que YAML no leería tal cual: con `": "` o `" #"`, con un indicador al principio o con dos puntos al final. La regla coincide con PyYAML en las doce descripciones y en once casos límite, entre ellos la descripción antigua de `ui-quality`.
- `python -m unittest discover -s tests -v`: **49 tests** en verde con Python 3.11, 3.12 y 3.13; el nuevo comprueba esa regla.
- mutator, en `src/mutator/workers.py` del commit de `sources.json`: cada worker copia el archivo mutado y los módulos JavaScript y TypeScript que lo importan, directa o indirectamente, y enlaza el resto al proyecto. Por eso un componente `.astro`, `.vue` o `.svelte` carga el módulo sin mutar. `metric-tools.md` lo recoge, y la skill de Astro habla de módulos JavaScript y TypeScript en vez de solo `.ts` y `.js`.

### Límites y comprobaciones pendientes

- mutator sigue sin ejecutarse: lo anterior sale de su código. Queda para el piloto.

## 2026-12-13: skill de Astro y parte web de ui-quality

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13, Node.js 22.23.5 y npm 10.9.9. Rama `skills-web`, sobre `agentes-por-fase` en 4bbc379, sesión 4. Las pruebas corrieron en un proyecto Astro mínimo escrito a mano en un directorio temporal fuera del repositorio, porque `npm create astro` no pudo descargar su plantilla.

### Resultados ejecutados

- `python manage.py validate`: doce skills y dos planificadas (kmp y swift).
- `python -m unittest discover -s tests -v`: **48 tests** en verde con Python 3.11, 3.12 y 3.13.
- Astro 7.5.1 con Vitest 5.1.2: tests de módulos, de componentes con la Container API (`renderToString` con `props` y `slots`), de aceptación y de propiedades con `@fast-check/vitest` 0.6.2, por carpeta con `npx vitest run tests/<carpeta>` y todos con `npm test` (`vitest run`): 16 de 16 en verde. La configuración de Vitest, los scripts de `package.json` y los ejemplos de test de `references/testing.md` corrieron tal cual. Sin `include`, Vitest carga los specs de Playwright y falla con «Playwright Test did not expect test() to be called here».
- Cobertura con `@vitest/coverage-v8` 5.1.2: los `.astro` aparecen con líneas y ramas del frontmatter, sin entradas por función, y los reporteros por defecto no escriben LCOV.
- Playwright 1.66.0 contra `astro preview`: el primer intento falló con «Process from config.webServer exited early», porque Astro detectó un agente y arrancó el servidor en segundo plano. Con la configuración de `references/testing.md`, que fija `ASTRO_PREVIEW_BACKGROUND=0`, 5 de 5 en verde: un escenario con `test.step`, un mensaje de error, el foco con teclado, axe con las etiquetas WCAG A y AA, `wcag22aa` incluida, sin violaciones, y reflow a 320 px sin desbordamiento. Al terminar no queda ningún servidor: `npx astro preview status` responde en JSON que no hay ninguno.
- `npm run build` con `astro check && astro build`: TypeScript 6.0.3 y `@astrojs/check` 0.9.12 dan 0 errores en 18 archivos. Un error de tipos en `playwright.config.ts` hace que `astro check` termine con 1 hasta instalar `@types/node`.
- `astro build`: una etiqueta sin cerrar rompe el build con «Expected corresponding JSX closing tag»; un `div` dentro de un `p` pasa sin cambios; con `compressHTML` por defecto desaparece el espacio entre dos `span` en líneas distintas, y `{" "}` lo conserva.
- ESLint 10.17.0 con `eslint-plugin-astro` 3.2.3, `typescript-eslint` 8.75.0 y `eslint-plugin-jsx-a11y-x` 0.2.1, con la configuración de `references/tooling.md`: `complexity` informa de funciones en `.ts` y en el `<script>` de un `.astro`, no del frontmatter; las reglas de accesibilidad saltan en plantillas `.astro`; `no-restricted-imports` detiene un import de `astro:assets` y otro de un `.astro` en `src/lib`, y también se aplica al frontmatter. `eslint-plugin-jsx-a11y` 6.10.2 no se instala junto a ESLint 10 (ERESOLVE).
- Prettier 3.10.2 con `prettier-plugin-astro` 1.1.2 analiza los `.astro` y `--check` termina con 1 al listar los archivos sin formatear. jscpd 5.4.3 encuentra el bloque de plantilla repetido entre dos componentes `.astro`. `npm audit --omit=dev` informa de cuatro avisos moderados en dependencias de Astro (svgo, css-select y css-what).
- Home aislado: `install`, `check` y `uninstall` con `--client all` sin errores; las doce skills llegan a los tres clientes, `astro` con sus tres referencias.
- `manage.py agents --pack 6 --client claude --client codex` en un proyecto con `astro.config.mjs`: detecta astro sin avisar de skills planificadas. Coder, cleaner, architect, hardener, qa y reviewer precargan astro; specifier, coder, qa y reviewer, ui-quality. Los 7 TOML de Codex se parsean con `tomllib` y ningún agente menciona «card».
- La descripción de `ui-quality` no era YAML válido: PyYAML respondía «mapping values are not allowed here» por los dos puntos de «apps: view states». Se reescribió sin ellos, y las descripciones de las doce skills se parsean ahora con PyYAML.
- Las secuencias de seis palabras que las páginas nuevas comparten con los archivos web de antislop, los README de los paquetes usados y los de crapper, dryer y mutator son solo código: imports, la cadena del viewport y la llamada a `AxeBuilder`. Una frase de `tooling.md` que repetía el README de `eslint-plugin-astro` se reescribió.

### Límites y comprobaciones pendientes

- crapper, dryer y mutator no se ejecutaron: el modo de permisos de la sesión bloqueó el lanzador de crapper, que crea su entorno virtual e instala dependencias, y no se buscó otra vía. Lo que la skill dice de ellos sale de su código en los commits de `sources.json`: los comandos de cobertura para TypeScript, el `npm test` de mutator y la copia en sus workers solo de los importadores `.ts` y `.js`, por la que un test de componente no mata mutantes. Queda para el piloto.
- Playwright usó el Chrome for Testing 158 del sistema con `channel: 'chrome'`, añadido en una configuración local que importa la de la referencia, porque el Chromium que espera Playwright 1.66 no estaba descargado. `npx playwright install --with-deps` no se ejecutó.
- No se verificó ninguna comprobación de ciclos para `.astro`: `eslint-plugin-import-x` no informó de nada sin un resolver configurado, y dependency-cruiser no documenta `.astro`. La skill pide leer los imports.
- StrykerJS no se ejecutó: los tipos de archivo que muta salen del código de `@stryker-mutator/instrumenter` 10.1.1.
- Las comprobaciones de `web.md` que axe no cubre, como estados, diálogos, `forced-colors` y zonas seguras, salen de WCAG, APG, MDN y web.dev, sin lector de pantalla ni dispositivo real.
- `tests/behavior-cases.json` suma dos escenarios de `astro` y uno de la parte web de `ui-quality`, 34 en total, como comprobación editorial.

## 2026-12-13: issues de It's a Plan en el pipeline

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13. Rama `agentes-por-fase`, a continuación de la sesión 3.

### Resultados ejecutados

- «Tarjeta» y «card» pasan a «issue» en skills, agentes, `catalog.json`, `manage.py`, README y docs. `archive/` y las entradas anteriores de este registro no cambian, y fuera de ellos no queda ninguna aparición.
- `python manage.py validate`: once skills y tres planificadas.
- `python -m unittest discover -s tests -v`: **48 tests** en verde con Python 3.11, 3.12 y 3.13.
- `manage.py agents --pack 6 --client claude --client codex` en un proyecto de prueba: ningún agente menciona «card», la ley común dice que solo el orquestador usa el tracker, el specifier escribe `spec/WEB-42.md` y el traspaso lleva `Issue: <identifier> <title>`. Los 7 TOML de Codex se parsean con `tomllib`.
- It's a Plan, solo lectura con su MCP: `get_project` devuelve las columnas con `stateType` y `position` (FORMRELAY tiene dos `started`, «En curso» y «En revisión»), `get_issue_by_number` lee una issue por clave y número, y `list_project_repositories` devuelve una lista vacía en FORMRELAY. No se movió, creó ni comentó ninguna issue.
- Integración Git de It's a Plan, leída en su código y sus tests (`apps/api/src/modules/git`): una palabra de cierre (`fixes`, `closes`, `resolves`, `implements` y sus variantes) delante del identificador enlaza la PR y mueve la issue a `completed` al fusionar en la rama por defecto; `refs` o `part of` solo enlazan; `skip` o `ignore` anulan el identificador; con una palabra de cierre y otra que solo enlaza, cuenta el cierre; el identificador sin palabra delante no hace nada. En una rama, el identificador justo después de una `/` la enlaza. Una PR que no es borrador mueve la issue al abrirse solo si los ajustes del proyecto fijan esa columna.
- Ninguna secuencia de seis palabras del pipeline, la ley común y las fases coincide con swarm-forge, salvo su URL, ni con la guía del servidor MCP de It's a Plan.

### Límites y comprobaciones pendientes

- Ningún paso del tablero se ejecutó: mover, comentar o crear issues queda para el piloto, sobre una issue real que elijas.
- La integración Git no se probó: FORMRELAY no tiene su repositorio conectado, y el comportamiento sale de la rama `main` de It's a Plan, sin comprobar que tu instancia tenga esa versión.
- `tests/behavior-cases.json` suma cuatro escenarios de `pipeline` con It's a Plan, 31 en total, como comprobación editorial.

## 2026-12-13: skills de backend

Entorno: el mismo Linux, con Python 3.11, 3.12 y 3.13, Go 1.24.7, Docker Compose v5.7.1 sin daemon y PostgreSQL 16.15. Rama `agentes-por-fase`, sesión 3.

### Resultados ejecutados

- `python manage.py validate`: once skills y tres planificadas (astro, kmp y swift).
- `python -m unittest discover -s tests -v`: **48 tests** en verde con Python 3.11, 3.12 y 3.13. Los dos tests de stacks ya no dependen de qué skills de stack existen: declaran un stack ficticio en su catálogo temporal.
- Go, en un módulo mínimo: `go test -race -cover`, `go test -coverprofile` con `go tool cover -func`, `go vet`, `gofmt -l`, `go mod tidy -diff` y un fuzz test con `-fuzz` y `-fuzztime`. Con varios paquetes, `-fuzz` falla con «cannot use -fuzz flag with multiple packages». Con `go 1.21` en `go.mod` los cierres comparten la variable del bucle y con `go 1.22` no, y un puntero nil devuelto como `error` no es nil. El código de `cmd/go` confirma que `go tool` encuentra una herramienta de `go.mod` por el último elemento de su ruta.
- Supabase: las reglas de RLS y el test de `skills/supabase/references/rls.md` corrieron en PostgreSQL 16.15 con pgTAP y `pg_prove`, con `auth.uid()` simulado como en Supabase a partir de `request.jwt.claim.sub`: 5 de 5 en verde. Sin política de `select`, un `update` no cambia ninguna fila, y un `with check` violado lanza `42501`. Con el `with check` aflojado, el test falla.
- Compose, con un archivo de ejemplo: `docker compose config --quiet` termina con estado 1 si falta una variable `${VAR:?}` o si una condición de `depends_on` está mal escrita, y avisa de que el atributo `version` está obsoleto. Los servicios con perfil quedan fuera salvo con `--profile`, `-p` cambia el nombre del proyecto, un segundo `-f` sobrescribe valores y `!reset []` vacía una lista heredada. `--lock-image-digests` necesita el daemon.
- Home aislado: `install`, `check` y `uninstall` con `--client all` sin errores; las once skills llegan a los tres clientes.
- `manage.py agents --pack 6` en un proyecto con `go.mod`, `supabase/config.toml` y `compose.yaml`: detecta los tres stacks sin avisos de skills planificadas. Coder, cleaner, architect, hardener, qa y reviewer precargan go, supabase y compose; el specifier, solo testing. Los 7 TOML de Codex se parsean con `tomllib`.
- Ninguna secuencia de seis palabras de las skills nuevas coincide con swarm-forge ni con los README de crapper, dryer y mutator, salvo URLs y la lista de lenguajes.

### Límites y comprobaciones pendientes

- crapper, dryer y mutator no se ejecutaron: el modo de permisos de la sesión bloqueó crear su entorno virtual e instalar sus dependencias. Sus flags y códigos de salida salen de sus README y de la ayuda de su CLI en los commits de `sources.json`. Quedan para el piloto.
- La CLI de Supabase no se ejecutó, y `supabase start` necesita Docker. Sus comandos y flags salen de la referencia de la CLI v3; el test de RLS corrió en PostgreSQL sin el stack de Supabase.
- Sin daemon de Docker no se arrancó ningún servicio. `up --wait`, `--exit-code-from` y `down` se comprobaron solo en la ayuda local y en la documentación, que no coinciden: la ayuda de v5.7.1 dice que `--wait` implica `--detach` y la web que transmite los logs salvo con `--detach`. Por eso la skill usa los dos flags juntos.
- govulncheck no se instaló ni se ejecutó; su uso y sus códigos de salida salen de pkg.go.dev.
- `tests/behavior-cases.json` suma seis escenarios, dos por skill, 27 en total, como comprobación editorial.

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
