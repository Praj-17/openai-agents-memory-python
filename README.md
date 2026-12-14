# OpenAI Agents API: Memory and History Across Sessions in Python

Companion code for my Medium post **"How to Give an OpenAI Agents API Agent Memory and History Across Sessions in Python"**.

📖 **Blog post:** [How to Give an OpenAI Agents API Agent Memory and History Across Sessions in Python](https://pub.towardsai.net/how-to-give-an-openai-agents-api-agent-memory-and-history-across-sessions-in-python-31245e379c19) (Towards AI).

The beta OpenAI Agents API has two built-in tools, `memory` and `history`. Memory is a store of editable text notes with a path and a revision number. History is a searchable store of messages from every session you attach to it. This repo runs 8 live experiments that show what a brand new session can and cannot remember.

![One agent, two sessions, two stores](images/01-architecture.png)

## 🔬 What the experiments found

| Test | What happened |
| --- | --- |
| No store | A fresh session said it did not know my units (6.9 s) |
| Memory store | A fresh session listed the notes, read `preferences.md` and answered correctly (8.9 s) |
| History store | Found a booking code from an older session with one search |
| Editing a note from code | `expected_revision` works, and a stale write was rejected with a real 409 |
| Agent updates its own note | The revision number bumped when a preference changed |
| Unattached session | Invisible to history search. The agent tried eight searches in 16.9 s before giving up |

The full write up, with the gotchas and what I would do in production, is in the blog post.

```python
tools = [
    {"type": "memory", "store_id": memory_store.id},
    {"type": "history", "store_id": history_store.id},
]
```

## 🚀 Quickstart

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=...   # your own key, never commit it
python experiment.py        # runs all 8 tests and writes results.json
python charts.py            # redraws the 3 charts in images/ from results.json
```

Tested with `openai` 3.68.0 and `gpt-6.3-astra`. The Agents API is in beta, so names may change.

> Heads up: `experiment.py` creates small test memory and history stores on your account. History stores can be deleted from the SDK. At the time of writing there was no SDK delete method for memory stores.

## 📁 What's inside

| File | Purpose |
| --- | --- |
| `common.py` | `run()` helper that opens a fresh session with given tools, plus `tool_calls()` |
| `experiment.py` | The 8 live tests (A to F) |
| `results.json` | Raw outputs, tool calls and timings from my run |
| `charts.py` | Generates the architecture, latency and note revision charts |
| `images/` | The charts used in the post |

## 👋 About the author

Hi, I'm Prajwal Waykos. I write hands-on AI engineering tutorials where every number comes from code I actually ran.

* ✍️ Medium: [medium.com/@pwaykos1](https://medium.com/@pwaykos1)
* 🔗 LinkedIn: [linkedin.com/in/prajwal-waykos](https://www.linkedin.com/in/prajwal-waykos/)
* 🐙 GitHub: [github.com/Praj-17](https://github.com/Praj-17)
* 📅 Want to talk through agent memory? Book a chat with me on [Topmate](https://topmate.io/prajwal_waykos/2442158)

If this repo helped you, a ⭐ on GitHub and a clap on the Medium post would make my day.
