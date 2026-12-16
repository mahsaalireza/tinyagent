# tinyagent

An AI agent framework built from scratch in plain Python — no LangChain, no API key.
An LLM decides, tools do the work, and a loop connects them until there is a final answer.
The LLM is scripted (pre-written replies), so the project runs offline with no API key.
It also includes a 2-agent demo: a Planner splits a question into jobs and hands them to two Worker agents.


## Demo

Output of the 2-agent demo:

```
$ python planner.py 
→ A: calculate 23*47
→ B: time in Tokyo. Earlier results: 23*47 = 1081
→ A: save a note. Earlier results: 23*47 = 1081; got the Tokyo time
A: calculate 23*47 → 23*47 = 1081
B: time in Tokyo → got the Tokyo time
A: save a note → note saved
['23*47 = 1081']
```

**Result:** one question, 2 agents, 4 real tools, 3 jobs with dependencies — answered in one run, with a step limit so an agent can never loop forever.

## How it works

```mermaid
flowchart LR
    U[User question] --> A[Agent]
    A -- "send(prompt)" --> L[LLM]
    L -- "TOOL: name input / FINAL: answer" --> A
    A -- "run(input)" --> T[Tools]
    T -- result --> A
    A -- final answer --> U
```

1. The **Agent** sends the question to the **LLM**.
2. The LLM replies `TOOL: <name> <input>` (use a tool) or `FINAL: <answer>` (done).
3. On `TOOL`, the Agent finds the tool by name, runs it, and sends `Result: ...` back to the LLM.
4. This repeats until `FINAL`, or until `max_steps` is reached (`RuntimeError`).

The LLM is a `ScriptedLLM` (pre-written replies) so the agent can be tested offline, for free, with the same result every time. A real LLM can replace it without changing the Agent: both have `send(prompt)`.

## Tools

Every tool inherits from the abstract `Tool` class: a `name` and a `run(tool_input) -> str` method. The Agent treats all tools the same way (polymorphism).

| Tool | Name | Example input | What it does |
|---|---|---|---|
| `Calculator` | `calculator` | `23*47` | One `+ - * /` operation, via a dispatch dict — **no `eval()`** |
| `Clock` | `clock` | `Tokyo` | Current time in a city, using `zoneinfo` (offline) |
| `SaveNote` | `save_note` | `23*47 = 1081` | Saves a note to a shared `Notebook` |
| `RecallNotes` | `recall_notes` | `all` | Returns all notes, or `No notes yet.` |
| `FileReader` | `file_reader` | `hello.txt` | Reads a file **only inside one safe folder** |

## Design decisions

- **Tool = interface (ABC).** Adding a tool means writing one small class; the Agent never changes.
- **Shared memory by dependency injection.** `SaveNote` and `RecallNotes` receive the *same* `Notebook` object, so one writes and the other reads.
- **Security: no `eval()`, no path traversal.** The calculator uses a dict of `operator` functions. `FileReader` resolves the real path first and blocks anything outside its folder (`../.env` → `Access denied`).
- **Fast lookups.** Tools are stored in a dict by name (O(1)); the city → time zone table is built once at import.
- **Multi-agent: Planner + Workers.** The Planner's LLM returns `PLAN: A: job | B: job | A: job`. Jobs run in order; each later job receives the earlier results, so dependent jobs can use them.

## Project structure

```
tools.py     Tool base class + Calculator, Clock, Notebook, SaveNote, RecallNotes, FileReader
llm.py       ScriptedLLM (fake LLM for offline testing)
agent.py     Agent: the tool-calling loop with a step limit
planner.py   Planner: splits a question into jobs for two Worker agents
files/       the only folder FileReader may read
```

## Run it

```
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install tzdata               # time zone data on Windows
python agent.py                  # single agent demo
python planner.py                # 2-agent demo
```

## A bug I hit (and what it taught me)

My first agent loop ran **one tool and then stopped**. I had written `return result` inside the loop, so the function ended after the first tool call. The fix: the tool result is not the answer — it is the **next prompt** for the LLM (`prompt = f"Result: {result}"`), and only `FINAL:` ends the loop. This is the core idea of every tool-calling agent.

## Limits and next steps

- The LLM is scripted, so it cannot really *use* earlier results — the plumbing is real, the decisions are pre-written. Next: plug in a real LLM with function calling.
- Workers run one after another. Next: run independent jobs in parallel (`asyncio`) and keep the dependent ones waiting.
- Calculator handles one operation (`a op b`); full expressions would use `ast`, never `eval`.
- Next: feed tool errors back to the LLM instead of crashing, and add pytest tests.
