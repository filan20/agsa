# Multi-Agent Orchestration & Local LLM Integration

AGSA uses **CrewAI** to orchestrate local open-weights LLMs (via Ollama or vLLM).

---

## Agent Definitions

### 1. Green Software Auditor Agent
* **Role**: Green Software Auditor / Energy Efficiency Specialist.
* **Goal**: Analyze raw file snippets containing detected energy smells, evaluate algorithmic complexity, and explain their carbon impacts.
* **Backstory**: An expert in system architectures, compiler behaviors, and database processing.
* **Output**: A comprehensive optimization plan.

### 2. Refactor Expert Agent
* **Role**: Green Software Refactoring Expert.
* **Goal**: Take the Auditor's plan and original code, then rewrite the code to be efficient under a strict constraint of "zero-breaking changes".
* **Backstory**: An expert in algorithms and frameworks (Laravel, CodeIgniter, Django) who knows how to replace nested loops with linear maps and leverage database eager loading.

---

## Local LLM Setup (Ollama / vLLM)
To maintain complete data sovereignty (on-premises execution), the orchestrator connects to a local API endpoint (default: `http://localhost:11434`).

### Suggested Models:
- `deepseek-coder:6.7b-instruct`
- `llama3:8b-instruct`

### Parameters:
- **Temperature**: `0.1` (low temperature prevents code hallucinations and guarantees strict syntactic consistency).

---

## Resilience & Fallback
If Ollama is offline, AGSA dynamically triggers a fallback rule-based refactoring system to mock the agent's work, preventing server failures during local setup.
