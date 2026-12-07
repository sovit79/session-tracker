![banner](docs/images/banner.png)

[한국어](README.md) · [English](README.en.md) · [中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

# sessiontracker

Una instalación para todos los agentes de código. Escanea sesiones de **Hermes, Codex, Claude Code y OpenClaw** cada 30 minutos y las guarda en **un archivo Markdown por mes**: título, resumen del primer mensaje, actividad y un **comando de reanudación** listo para copiar.

```powershell
iwr https://raw.githubusercontent.com/sovit79/session-tracker/main/install.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/sovit79/session-tracker/main/install.sh | bash
```

## Comandos

| Comando | Qué hace |
|---|---|
| `sessiontracker` | lista de meses con conteo de sesiones |
| `sessiontracker 2026-12` | imprime el log de ese mes |
| `sessiontracker view 2026-12 --agent hermes` | filtro por agente |
| `sessiontracker search <texto>` | busca título/contenido/id |
| `sessiontracker sync` / `status` | sincroniza / muestra el programador |
| `sessiontracker install` / `uninstall` | registra / quita la tarea de 30 min |

## Soporte

| Agente | Almacenamiento | Reanudar | Verificado |
|---|---|---|---|
| Hermes | `%LOCALAPPDATA%\hermes\state.db` | `hermes --resume <id>` | 76 sesiones ✓ |
| Codex | `~/.codex/sessions/**/*.jsonl(.zst)` | `codex resume <id>` | 53 ✓ |
| Claude Code | `~/.claude/projects/*/*.jsonl` | `claude --resume <id>` (primero `cd`) | 11 ✓ |
| Gemini / pi / Continue / jcode / OpenClaw / Roo / Cline / Kilo / Amazon Q / Qwen / iFlow | ver rutas en README.en | ver tabla README.en | 21/4/1 ✓ / Roo 8 ✓ / varios sin instalar |

Datos en **el escritorio**: `Desktop\session-tracker\<agent>\YYYY-MM.md`; agentes que siguen la convención `~/.<name>/sessions` se detectan **automáticamente**.

Una sesión que cruza de mes permanece en el archivo de su mes inicial; su última actividad se actualiza en cada sincronización. Los meses nuevos generan archivos nuevos solos.

Trampas: los MD se regeneran por completo (no anotes a mano dentro), la DB de Hermes se abre en solo-lectura, los rollouts de Codex son zstd (los títulos salen de `history.jsonl`). Los agentes deben seguir el contrato de ida y vuelta en [AI-INSTALL.md](AI-INSTALL.md).

MIT. Sin tokens en el repo; tus sesiones quedan en tu carpeta personal. Hermanos: [ditto-winv](https://github.com/sovit79/ditto-winv) · [gridtile](https://github.com/sovit79/gridtile)
