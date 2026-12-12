import json
from common import *
import openai

log = {}
def rec(name, r, tools_used=None):
    t = r["res"].turn
    sess = client.beta.agents.sessions.retrieve(r["sid"]).to_dict()
    calls = tool_calls(r["sid"])
    entry = {"text": r["text"], "wall_secs": r["secs"], "turn_secs": (t.completed_at - t.started_at) if t.completed_at else None,
             "tool_calls": [(n, str(a or "")[:160]) for n, a in calls], "usage": sess.get("usage") or t.usage}
    log[name] = entry
    print("==", name, json.dumps(entry, default=str)[:900])
    return entry

# A. Baseline: no stores at all
rec("A1_baseline_tell", run([], "Remember for later: I always use metric units and Celsius, and my favourite editor is Neovim."))
rec("A2_baseline_ask", run([], "Which units and editor do I prefer? Check your saved notes and past sessions if you can. If you do not know, say you do not know."))

# B. Memory store only
mem = client.beta.agents.memory_stores.create(name="blog-memory-test")
log["mem_id"]=mem.id
print("memory store", mem.id)
tools_m = [{"type": "memory", "store_id": mem.id}]
rec("B1_mem_tell", run(tools_m, "Please remember: I always use metric units and Celsius, and my favourite editor is Neovim."))
notes = client.beta.agents.memory_stores.notes.list(mem.id)
log["B_notes_after_B1"] = [n.to_dict() for n in notes]
print("notes after B1", log["B_notes_after_B1"])
rec("B2_mem_ask_new_session", run(tools_m, "Which units and editor do I prefer? Check my saved notes. If you do not know, say so."))

# C. History store only
hist = client.beta.agents.history_stores.create(name="blog-history-test")
print("history store", hist.id)
tools_h = [{"type": "history", "store_id": hist.id}]
c1 = rec("C1_hist_tell", run(tools_h, "My Paris booking code is ZX721. Just acknowledge it in one short sentence."))
log["C1_sid"] = None
rec("C2_hist_ask_new_session", run(tools_h, "What was my Paris booking code? Search our past sessions for it."))
sessions = client.beta.agents.history_stores.sessions.list(hist.id)
log["C_history_sessions"] = [s.id for s in sessions]
print("history sessions", len(log["C_history_sessions"]))

# D. Application edits with revisions
nlist = list(client.beta.agents.memory_stores.notes.list(mem.id))
note = nlist[0]
full = client.beta.agents.memory_stores.notes.retrieve(note.id, store_id=mem.id)
log["D_note_before"] = full.to_dict()
print("note", full.to_dict())
upd = client.beta.agents.memory_stores.notes.update(note.id, store_id=mem.id, content=full.content + "- Exception: use Fahrenheit for weather only.\n", expected_revision=full.revision)
log["D_note_after"] = upd.to_dict()
print("updated", upd.to_dict())
try:
    client.beta.agents.memory_stores.notes.update(note.id, store_id=mem.id, content="stale write", expected_revision=full.revision)
    log["D_stale"] = "no error"
except openai.APIStatusError as e:
    log["D_stale"] = f"{e.status_code} {str(e)[:150]}"
print("stale write ->", log["D_stale"])
rec("D1_mem_after_edit", run(tools_m, "What temperature unit do I use for weather, and what for everything else? Check my notes."))

# E. Agent updates its own note when a preference changes (revision should bump)
rec("E1_agent_update", run(tools_m, "Change of plans: I now prefer Vim keybindings in VS Code instead of Neovim. Please update my notes."))
n2 = client.beta.agents.memory_stores.notes.retrieve(note.id, store_id=mem.id)
log["E_note_after_agent"] = n2.to_dict()
print("note after agent update", n2.to_dict())

# F. Both stores + a session that was NOT attached to the history store
tools_both = [{"type": "memory", "store_id": mem.id}, {"type": "history", "store_id": hist.id}]
rec("F1_unattached_tell", run([], "My Tokyo hotel reservation number is KQ-5521. Acknowledge briefly."))
rec("F2_both_ask_tokyo", run(tools_both, "Search past sessions for my Tokyo hotel reservation number. If you cannot find it say so."))
rec("F3_both_ask_units_and_paris", run(tools_both, "In one short answer: what editor do I prefer, and what is my Paris booking code?"))

json.dump(log, open("results.json", "w"), indent=1, default=str)
print("saved")
