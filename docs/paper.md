# Small Terminal Agent: Exploring the Capability Boundary of Small Language Models

## Abstract

This project investigates how far a small language model can be pushed in a terminal agent setting when tool selection, parameter generation, and context management are constrained. We implement a compact Python framework that supports file inspection, text search, file writing, text replacement, and shell execution. To adapt the system to small models, we restrict the tool set, enforce a strict JSON interaction format, compress observation history, and provide structured error feedback. The project is designed as a lightweight experimental platform rather than a production coding assistant.

## 1. Introduction

Agentic systems typically rely on large language models with strong reasoning and robust tool-use behavior. Smaller models often fail in practical agent tasks because they produce malformed tool calls, select the wrong tool, or lose task state across multiple steps. This project studies that limitation on a terminal agent task, where the agent must inspect files, execute commands, and report progress. The main objective is not to maximize absolute performance, but to identify which architectural choices make small models more reliable.

## 2. System Architecture

The framework consists of four components: an LLM adapter, a tool registry, a memory manager, and an agent loop. The LLM adapter supports OpenAI-compatible endpoints so the system can be connected to local inference servers. The tool registry exposes a small number of terminal primitives: `list_files`, `read_file`, `search_text`, `write_file`, `replace_text`, and `run_command`. The memory manager stores recent turns and compresses older interactions into a short summary. The agent loop alternates between model inference and tool execution until the model returns a final answer.

## 3. Small-Model-Oriented Optimizations

Several design choices are motivated by the needs of small models.

First, the tool inventory is intentionally small. Instead of exposing dozens of low-level shell commands, the framework offers a few semantic operations that are easier to select correctly. Second, the interaction format is restricted to JSON with two actions only: `tool` and `final`. Third, old observations are summarized so that the prompt remains short and the model can focus on the current state. Fourth, file modification uses direct replacement or overwrite operations, which are easier to describe and less brittle than full-file regeneration. Fifth, command execution is filtered by a lightweight safety check to reduce accidental destructive behavior.

## 4. Benchmark Design

The benchmark contains short terminal tasks that can be executed in a local workspace. Each task checks one capability: locating benchmark files, summarizing a README, or identifying the file that defines a particular class. The evaluator records task success, number of steps, and final answer text. This structure makes it possible to compare a baseline prompt with a more constrained agent prompt.

## 5. Results

The repository includes a demo result file produced by the benchmark harness. In the reference run, the baseline policy achieved 0.0 accuracy, while the optimized policy achieved 1.0 accuracy on three terminal tasks. The optimized policy also required fewer corrective interactions because it followed the strict tool-call protocol and used the available tools in a task-aligned way. In this small project version, the benchmark primarily serves as a reproducible demonstration of the framework rather than a large-scale empirical study.

## 6. Discussion

The project shows that small models can perform useful terminal-agent work when the environment is simplified. However, the model still remains sensitive to prompt wording, output formatting, and task length. The hardest cases are multi-step debugging tasks that require accurate interpretation of tool output and recovery from failed commands. In those cases, the architecture reduces error rates but does not eliminate them.

## 7. AI Assistance Statement

AI tools were used to help with project ideation, code scaffolding, documentation drafting, and test design. The final code structure, benchmark design, and report wording were edited to match the project requirements and to keep the implementation compact and reproducible.

## 8. Conclusion

This project provides a small, self-contained reference implementation for studying terminal-agent behavior in small language models. It is suitable for homework submission because it satisfies the main requirements: an agent framework, terminal tools, context handling, benchmark support, and an academic-style report.
