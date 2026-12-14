# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""Turn one run into a readable transcript.md for the judge.

    uv run bench/tools/transcript.py bench/results/<label>/<case>

Reads transcript.jsonl (Claude Code stream-json, OpenCode NDJSON or a Hermes
session export, detected automatically; for Hermes also usage.json), meta.json and work/, and writes transcript.md with: run
facts, the final answer, every message and tool call in order, and the files
the agent wrote (text files in full up to a limit, others by name). Prints
the run facts as JSON.
"""
import json
import sys
from pathlib import Path

import yaml

BENCH = Path(__file__).resolve().parents[1]
MAX_IN, MAX_OUT, MAX_FILE = 3000, 2000, 12000
TEXT_EXT = {".py", ".md", ".txt", ".json", ".csv", ".yaml", ".yml", ".sh", ".r", ".m"}


def cut(s, n):
    s = s if isinstance(s, str) else json.dumps(s, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + f"\n[... {len(s) - n} more characters]"


def tool_result_text(c):
    if isinstance(c, list):
        return "\n".join(x.get("text", f"[{x.get('type')}]") for x in c if isinstance(x, dict))
    return str(c)


def parse_claude(events):
    """Steps: ('text', str) | ('tool', name, input, output). Facts from the result events."""
    steps, outputs, results = [], {}, []
    for e in events:
        if e.get("type") == "user":
            for b in e.get("message", {}).get("content", []) or []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    outputs[b["tool_use_id"]] = tool_result_text(b.get("content"))
        elif e.get("type") == "assistant":
            for b in e.get("message", {}).get("content", []):
                if b.get("type") == "text" and b["text"].strip():
                    steps.append(["text", b["text"]])
                elif b.get("type") == "tool_use":
                    steps.append(["tool", b["name"], b.get("input"), b["id"]])
        elif e.get("type") == "result":
            results.append(e)
    for s in steps:
        if s[0] == "tool":
            s[3] = outputs.get(s[3], "[no result]")
    first, last = (results[0], results[-1]) if results else ({}, {})
    facts = {"turns": first.get("num_turns"), "cost_usd": last.get("total_cost_usd"),
             "duration_s": round(first.get("duration_ms", 0) / 1000),
             "status": first.get("subtype", "no result event")}
    return steps, first.get("result", ""), facts


def parse_opencode(events):
    steps, errors, n_steps, tok = [], [], 0, {"input": 0, "output": 0, "reasoning": 0}
    t0 = t1 = None
    for e in events:
        p, ts = e.get("part", {}), e.get("timestamp")
        t0, t1 = t0 or ts, ts or t1
        if e["type"] == "text" and p.get("text", "").strip():
            steps.append(["text", p["text"]])
        elif e["type"] == "tool_use":
            st = p.get("state", {})
            out = st.get("output") if "output" in st else st.get("error", f"[{st.get('status')}]")
            steps.append(["tool", p.get("tool"), st.get("input"), out])
        elif e["type"] == "step_finish":
            n_steps += 1
            for k in tok:
                tok[k] += p.get("tokens", {}).get(k, 0)
        elif e["type"] == "error":
            err = e.get("error", e)
            errors.append(err.get("message", str(err)) if isinstance(err, dict) else str(err))
            steps.append(["error", json.dumps(err)[:1000]])
    # final answer: the text after the last tool call
    last_tool = max((i for i, s in enumerate(steps) if s[0] == "tool"), default=-1)
    answer = "\n\n".join(s[1] for s in steps[last_tool + 1:] if s[0] == "text")
    status = "ok" if answer else (f"error: {errors[-1]}" if errors else
                                  "no final answer" if events else "error: no output")
    facts = {"turns": n_steps, "tokens": tok,
             "duration_s": round((t1 - t0) / 1000) if t0 and t1 else None, "status": status}
    return steps, answer, facts


def parse_hermes(events, run):
    """Hermes `sessions export --format jsonl`: one session record with its messages."""
    sess = events[0] if events else {}
    msgs = sess.get("messages", [])
    outputs = {m.get("tool_call_id"): m.get("content") for m in msgs if m.get("role") == "tool"}
    steps = []
    for m in msgs:
        if m.get("role") != "assistant":
            continue
        if (m.get("content") or "").strip():
            steps.append(["text", m["content"]])
        for tc in m.get("tool_calls") or []:
            f = tc.get("function", {})
            try:
                args = json.loads(f.get("arguments") or "{}")
            except ValueError:
                args = f.get("arguments")
            out = outputs.get(tc.get("id"), outputs.get(tc.get("call_id"), "[no result]"))
            inner = args.get("calls") if f.get("name") == "tool_call" and isinstance(args, dict) else None
            if isinstance(inner, list) and inner:
                # Hermes's on-demand tools (here the braina MCP tools) are invoked through
                # tool_call: list each inner call under its own name; the combined result
                # goes with the first.
                for k, c in enumerate(inner):
                    steps.append(["tool", c.get("name"), c.get("arguments"),
                                  out if k == 0 else "[result combined with the call above]"])
            else:
                steps.append(["tool", f.get("name"), args, out])
    u = json.loads((run / "usage.json").read_text()) if (run / "usage.json").exists() else {}
    last_tool = max((i for i, s in enumerate(steps) if s[0] == "tool"), default=-1)
    answer = "\n\n".join(s[1] for s in steps[last_tool + 1:] if s[0] == "text")
    reason = u.get("turn_exit_reason") or ""
    if u.get("failed") or not msgs:
        status = f"error: {reason or u.get('error') or 'no output'}"
        answer = "" if u.get("failed") else answer
    else:
        status = "ok" if answer else f"no final answer ({reason})" if reason else "no final answer"
    t0, t1 = sess.get("started_at"), sess.get("ended_at") or sess.get("last_activity_at")
    facts = {"turns": u.get("api_calls"),
             "tokens": {"input": u.get("input_tokens"), "output": u.get("output_tokens"),
                        "reasoning": u.get("reasoning_tokens")},
             "duration_s": round(t1 - t0) if t0 and t1 else None, "status": status,
             "exit_reason": reason}
    return steps, answer, facts


def _env_dirs(work):
    """Python environments, package folders (pip --target) and caches an agent may create."""
    return {d.parent for d in work.rglob("pyvenv.cfg")} | \
        {d.parent for d in work.rglob("*.dist-info")} | \
        {d for d in work.rglob("*") if d.is_dir() and d.name in ("site-packages", "node_modules")}


def files_section(work, inputs):
    lines, skip = [], _env_dirs(work)
    for f in sorted(p for p in work.rglob("*") if p.is_file()):
        rel = f.relative_to(work)
        if str(rel) in inputs or any(part.startswith(".") for part in rel.parts[:-1]) \
                or any(d in f.parents for d in skip):
            continue
        if f.suffix.lower() in TEXT_EXT:
            lines += [f"### {rel}", "```", cut(f.read_text(errors="replace"), MAX_FILE), "```"]
        elif f.suffix == ".ipynb":
            try:
                cells = json.loads(f.read_text())["cells"]
                src = "\n\n".join(f"# [{c['cell_type']}]\n" + "".join(c["source"]) for c in cells)
            except Exception as ex:
                src = f"[unreadable notebook: {ex}]"
            lines += [f"### {rel} (cell sources)", "```", cut(src, MAX_FILE), "```"]
        else:
            lines.append(f"- {rel} ({f.stat().st_size} bytes)")
    return lines or ["(none)"]


def main(run):
    run = Path(run)
    events = [json.loads(l) for l in (run / "transcript.jsonl").read_text().split("\n") if l.strip()]
    meta = json.loads((run / "meta.json").read_text()) if (run / "meta.json").exists() else {}
    if meta.get("agent") == "hermes" or (events and "messages" in events[0]):
        agent, (steps, answer, facts) = "hermes", parse_hermes(events, run)
    elif meta.get("agent") == "opencode" or any("part" in e for e in events):
        agent, (steps, answer, facts) = "opencode", parse_opencode(events)
    else:
        agent, (steps, answer, facts) = "claude", parse_claude(events)
    facts = {"agent": agent, **meta, **facts,
             "tool_calls": sum(s[0] == "tool" for s in steps)}
    case = BENCH / "cases" / meta.get("case", run.name) / "case.yaml"
    inputs = set(yaml.safe_load(case.read_text())["inputs"]) if case.exists() else set()

    md = [f"# Run {facts.get('case', run.name)}", "", "```json", json.dumps(facts, indent=1), "```",
          "", "## Final answer", "", answer.strip() or "(no final answer)", "", "## Transcript", ""]
    for s in steps:
        if s[0] == "text":
            md += ["**assistant:**", "", s[1].strip(), ""]
        elif s[0] == "error":
            md += ["**error:**", "```", s[1], "```", ""]
        else:
            md += [f"**tool call `{s[1]}`**", "```json", cut(s[2], MAX_IN), "```",
                   "result:", "```", cut(s[3] or "", MAX_OUT), "```", ""]
    md += ["## Files written", ""] + files_section(run / "work", inputs)
    (run / "transcript.md").write_text("\n".join(md) + "\n")
    print(json.dumps(facts))


if __name__ == "__main__":
    for r in sys.argv[1:]:
        main(r)
