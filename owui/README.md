# owui

Open WebUI as code for Company Chat.

| Path | What |
| --- | --- |
| `functions/` | Open WebUI functions, uploaded as source. `scope_guard.py`: the global filter that refuses off-topic requests. |
| `presets/functions.json` | Which functions to install, active/global, and their valves (`${VAR}` from `.env`). |
| `presets/knowledge.json` | Knowledge bases: key = folder under `knowledge/`, with name and description. |
| `presets/models.json` | Assistants: base model, knowledge, parameters, suggestions; `system-prompt.md` is their prompt. |
| `src/company_chat_owui/` | `owui pdfs` (Markdown → PDF) and `owui seed` (apply all of the above through the admin API). |
| `evals/` | `guard_eval.py`: the guard's classifier on labelled cases, against a live Ollama. |

```sh
uv run owui pdfs    # render knowledge/*/*.md to PDF
uv run owui seed    # idempotent: install functions, index new PDFs, create/update assistants
uv run python evals/guard_eval.py --model qwen3:8b
```
