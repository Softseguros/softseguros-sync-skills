# Skill del Sincronizador de Softseguros

Skills (formato abierto Agent Skills, `SKILL.md`) que le enseñan a un agente de IA a usar bien
el MCP del Sincronizador de Softseguros (`https://sync-api.softseguros.com/mcp`): qué tool usar
para cada cosa, cómo buscar sin quedarse en vacío, qué significa cada estado, cómo crear una
póliza desde un PDF o aplicar un anexo, cómo leer el correo de la agencia, cómo asignar vendedores
a las pólizas y qué hacer con cada error.

Funciona en Claude (Code, Desktop y claude.ai), ChatGPT y Codex, opencode y Hermes Agent, porque
todos leen el mismo formato.

Necesitas una cuenta en el Sincronizador de Softseguros: la skill guía el uso del MCP, no da
acceso a él.

## Qué skills hay

| Skill | Para qué | Estado |
| --- | --- | --- |
| `softseguros-sync` | La base: qué tool usar, cómo buscar, permisos, escrituras y errores | 1.1.0 |
| `softseguros-sync-renovaciones` | Informe de renovaciones: qué vence, qué ya se renovó, qué falta y por dónde empezar | 0.1.0, en revisión |
| `softseguros-sync-cartera` | Reporte de cartera por edades y plan de cobro, con borradores de mensajes | 0.1.0, en revisión |
| `softseguros-sync-comisiones` | Consulta y diagnóstico de comisiones: extractos, liquidaciones, convenios y por qué una comisión salió así (solo lectura) | 0.1.0, en revisión |

Las dos de proceso producen un entregable y son de solo lectura; complementan a la base, que es la
que explica cada tool. Se instalan juntas con los comandos de abajo.

## Instalar

### Con un comando (Claude Code, Codex, opencode, Hermes)

```bash
curl -fsSL https://raw.githubusercontent.com/Softseguros/softseguros-sync-skills/main/install.sh | bash
```

Detecta qué agentes hay en el equipo e instala la skill en cada uno. Para elegir uno, o con el
repositorio ya clonado:

```bash
./install.sh --agent claude
```

```bash
./install.sh --agent all
```

En Windows (PowerShell), con el repositorio clonado:

```powershell
.\install.ps1
```

| Agente | `--agent` | Dónde queda |
| --- | --- | --- |
| Claude Code | `claude` | `~/.claude/skills/softseguros-sync/` |
| Codex CLI (OpenAI) | `codex` | `~/.agents/skills/softseguros-sync/` |
| opencode | `opencode` | `~/.config/opencode/skills/softseguros-sync/` |
| Hermes Agent | `hermes` | `~/.hermes/skills/softseguros-sync/` |
| Otro agente | `--dir <carpeta de skills>` | la carpeta que indiques |

Otras opciones: `--project` (instala en el proyecto actual: `.claude/skills`, `.agents/skills`,
`.opencode/skills`), `--uninstall`, `--dry-run`, `--help`. Reinstalar reemplaza la versión
anterior; el instalador nunca toca una carpeta que no sea esta skill.

Instala todas las skills del repositorio (una sola instalación). Después de instalar, reinicia el agente.

Una versión antigua de Codex que todavía lea `~/.codex/skills`:

```bash
CODEX_SKILLS_DIR="$HOME/.codex/skills" ./install.sh --agent codex
```

### Otras formas

Con el instalador comunitario de skills:

```bash
npx skills add Softseguros/softseguros-sync-skills
```

En Claude Code, como plugin:

```
/plugin marketplace add Softseguros/softseguros-sync-skills
/plugin install softseguros-sync@softseguros
```

### ChatGPT y claude.ai (se sube un archivo)

Estas dos aplicaciones no leen carpetas del equipo: la skill se sube.

- **claude.ai y Claude Desktop:** Ajustes › Capacidades › Skills › Subir skill, y elige
  `dist/softseguros-sync.zip` (o abre `dist/softseguros-sync.skill`). Cada skill se sube por
  separado: también `dist/softseguros-sync-renovaciones.zip`, `dist/softseguros-sync-cartera.zip` y `dist/softseguros-sync-comisiones.zip`.
- **ChatGPT:** en el apartado de Skills, Crear › Subir desde el equipo, y elige
  `dist/softseguros-sync.zip` (y los de las otras skills). Requiere un plan con Skills y que el administrador del espacio de
  trabajo lo permita; el nombre exacto del menú cambia entre versiones.

**Dónde descargar los paquetes** (cuando esta rama esté en `main`):

| Skill | Descarga |
|---|---|
| Base | [softseguros-sync.zip](https://github.com/Softseguros/softseguros-sync-skills/raw/main/dist/softseguros-sync.zip) |
| Informe de renovaciones | [softseguros-sync-renovaciones.zip](https://github.com/Softseguros/softseguros-sync-skills/raw/main/dist/softseguros-sync-renovaciones.zip) |
| Reporte de cartera y cobro | [softseguros-sync-cartera.zip](https://github.com/Softseguros/softseguros-sync-skills/raw/main/dist/softseguros-sync-cartera.zip) |
| Comisiones | [softseguros-sync-comisiones.zip](https://github.com/Softseguros/softseguros-sync-skills/raw/main/dist/softseguros-sync-comisiones.zip) |

Estos enlaces funcionan sin cuenta solo mientras el repositorio sea público; si pasa a privado, se
descargan con acceso al repositorio. Para actualizar una skill, vuelve a subir el `.zip` nuevo.

## Conectar el MCP

Cada agente necesita el servidor conectado con la llave de API de la persona:
[docs/conectar-mcp.md](docs/conectar-mcp.md).

## Probar que funciona

Con la skill instalada y el MCP conectado, pídele al agente:

- «¿Qué pólizas se me vencen la próxima semana en Bolívar y cuáles ya tienen renovación?»
- «Busca la póliza 580-40-900000012345.» (debe usar `search`, no `policy_number`)
- «Llegó por correo un anexo de SURA para la póliza X; aplícalo.» (debe mostrar el plan y esperar
  tu «sí» antes de confirmar)
- «Asígnale a Juan Pérez la póliza 1012345678 de SURA.» (debe mostrar el % y la base que le
  quedan y esperar tu «sí» antes de guardar)
- «Quita a Ana Gómez de esa póliza.» (debe mostrar la lista antes y después y esperar tu «sí»)
- «Hazme el informe de renovaciones de la semana que viene.» (debe consultar por estado, separar lo
  ya renovado de lo pendiente y dar la prima por moneda)
- «Dame el reporte de cartera vencida de HDI.» (debe clasificar por días de mora y decir qué
  aseguradoras no reportan cartera)
- «¿Por qué la comisión de la póliza 1012345678 quedó por conciliar?» (debe leer la comisión y explicar la causa y qué hacer en la app; solo lee)

## Qué trae

```
skills/softseguros-sync-renovaciones/   informe de renovaciones (SKILL.md, references/, evals/)
skills/softseguros-sync-cartera/        reporte de cartera y plan de cobro (SKILL.md, references/, evals/)
skills/softseguros-sync-comisiones/     consulta y diagnóstico de comisiones (SKILL.md, references/, evals/)
skills/softseguros-sync/
  SKILL.md                    lo que el agente lee siempre: mapa de tools y reglas comunes
  references/                 se leen según la tarea
    consultas.md                pólizas, pagos, anexos, certificados
    archivos.md                 Archivos
    crear-poliza-desde-pdf.md   borradores de principio a fin
    anexos-y-cancelaciones.md   cuando el PDF no es una póliza nueva
    correo.md                   correo procesado y buzón en vivo
    vendedores.md               buscar, agregar y cambiar los vendedores de las pólizas
    recetas.md                  tareas de varios pasos
    errores.md                  mensajes de error y resultados vacíos
  evals/                      casos de prueba (no se instalan)
install.sh · install.ps1      instaladores
dist/                         el .zip y el .skill para subir
docs/
  conectar-mcp.md             cómo conectar el servidor en cada agente
  tools-del-mcp.md            las tools tal como el servidor las describe
scripts/                      validar y empaquetar
.claude-plugin/               para distribuirlo como plugin de Claude Code
```

La base es una sola skill a propósito: las reglas que más errores evitan (identificadores,
búsqueda exacta o parcial, permisos, confirmar antes de escribir, el correo como dato) valen para
todas las tools, y las tareas reales cruzan temas, del correo al borrador y de ahí a la póliza.

Las skills de proceso son aparte porque tienen otro propósito: no explican tools, entregan un
informe con una estructura fija, reglas de cálculo y una lista de verificación. Cada una repite las
pocas reglas que necesita (identificadores, fechas, paginación) para funcionar sola, y avisa lo que
el MCP no puede decir. Para una consulta suelta se usa la base.

## Contribuir

`scripts/tool-catalog.json` es el catálogo de tools del servidor (nombre, parámetros,
descripción y `scopes`, los permisos que pide cada una; sin `scopes` es de cualquier miembro).
`python3 scripts/render_tool_catalog.py > docs/tools-del-mcp.md` escribe el catálogo completo, y
`--role <rol>` (`admin`, `operations_commissions`, `operations`, `commissions`, `reader`) solo lo
que ve ese rol, para las pruebas. Después de cambiar la skill:

```bash
python3 scripts/validate.py
```

Falla si la skill nombra una tool o un parámetro que no está en el catálogo, si una tool del
catálogo no está explicada, si un enlace está roto o si `SKILL.md` se sale del formato. Con todo
en orden:

```bash
python3 scripts/build.py
```

vuelve a generar `dist/`. Los scripts solo usan la biblioteca estándar de Python 3.

`skills/softseguros-sync/evals/` trae casos de prueba, cada uno con el mensaje de la persona y
las afirmaciones que una buena respuesta cumple, en el formato de `claude plugin eval`. Son
pruebas «en papel»: el agente recibe el catálogo de tools y escribe el plan de llamadas, sin
conexión con el MCP.

## Estado

- `install.sh` está probado en Linux para los cuatro agentes. No se ha probado en macOS.
- `install.ps1` no se ha ejecutado todavía.
- Las rutas de Codex, opencode y Hermes salen de su documentación pública.
- Los ejemplos de conexión del MCP para Codex, Hermes y ChatGPT no se han probado.

Si algo no coincide con tu agente, abre un issue.

## Pruebas automáticas

Sin dependencias: solo Python 3 y bash.

```bash
python3 -m unittest discover -s tests -t . -v
```

Comprueban, sin conexión al servidor, que:

- el validador detecta cada tipo de error (frontmatter, enlaces, tools y parámetros, evals);
- `dist/` coincide con las skills y el empaquetado es reproducible y no incluye `evals/`;
- `install.sh` instala, quita y respeta lo que no es suyo en un HOME falso, y `install.ps1` instala las mismas skills;
- los casos de `evals/` están completos y el catálogo de los de proceso no supera el límite que rompió la evidencia del juez;
- las skills de proceso son de solo lectura, no llevan llaves ni datos reales, y sus reglas (tramos de mora, plazo de gracia, tasa de renovación) son coherentes.

No sustituyen la guía de pruebas con el MCP conectado: esas validan el comportamiento del agente.

## Licencia

[MIT](LICENSE). © 2026 Softseguros.
