# Small Terminal Agent

Small Terminal Agent is a compact Python framework for exploring the tool-calling limits of small language models on terminal-style tasks.

## What it does

- runs a simple agent loop
- exposes a small set of terminal tools
- keeps short working memory
- provides a benchmark harness and example results

## Project layout

- `small_agent/` agent runtime and tools
- `benchmarks/` task list and evaluator
- `docs/paper.md` academic English report
- `results/` demo outputs

## Run

```bash
py -3 -m unittest discover -s tests -v
py -3 -m benchmarks.evaluator --output results/demo_results.json
```

To connect a real local model, set:

```bash
set SMALL_AGENT_MODEL=qwen3:4b
set SMALL_AGENT_BASE_URL=http://localhost:11434/v1
```

Then run:

```bash
py -3 run_real_agent.py
```

If no local model service is running, install Ollama, run `ollama pull qwen3:4b`, and retry the script from this project root.
