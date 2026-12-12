import time, json
from openai import OpenAI
client = OpenAI()
MODEL = "gpt-6.3-astra"

def run(tools, text, model=MODEL, **kw):
    """One turn in a brand new session. Returns dict of result, latency, usage, session id."""
    t0 = time.time()
    with client.beta.agents.sessions.create(
        agent={"model": model, "tools": tools + [{"type": "programmatic_tool_calling", "enabled": False}]},
        environment={"type": "none"},
        input=text,
        stream=True,
        **kw,
    ).with_result_collection() as stream:
        for _ in stream:
            pass
        res = stream.get_final_result()
    return {"text": res.output_text, "sid": res.session_id, "secs": round(time.time() - t0, 2), "res": res}

def tool_calls(session_id):
    items = client.beta.agents.sessions.items.list(session_id, order="asc", limit=100)
    out = []
    for it in items:
        d = it.to_dict()
        if d.get("type") == "function_call":
            out.append((d.get("name"), d.get("arguments")))
    return out
