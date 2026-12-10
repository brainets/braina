# /// script
# requires-python = ">=3.10"
# dependencies = ["pandas", "matplotlib", "tabulate"]
# ///
"""Tables and figures from graded runs.

    uv run bench/tools/report.py OUT_DIR LABEL_DIR [LABEL_DIR ...]

Each LABEL_DIR is bench/results/<label> with graded runs (<case>/grades.json).
Writes OUT_DIR/tables.md, OUT_DIR/runs.csv, OUT_DIR/items.csv and figures.
An optional OUT_DIR/names.json maps model ids to display names, e.g.
{"alias-code": "Qwen3.8 (alias-code)"} for a Blablador alias.
"""
import json
import re
import sys
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

LEVELS = ["full", "partial", "open", "trap"]
LAYERS = ["method", "params", "data", "stats", "report"]
INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"
BLUES = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 150, "savefig.bbox": "tight"})


def facts(run):
    t = (run / "transcript.md").read_text()
    f = json.loads(t.split("```json\n", 1)[1].split("```", 1)[0])
    calls = re.findall(r"^\*\*tool call `([^`]+)`", t, re.M)
    f["mcp_calls"] = sum(c.startswith(("braina_", "mcp__plugin_braina")) for c in calls)
    f["skill_calls"] = sum(c in ("skill", "Skill") for c in calls)
    f["tool_calls"] = len(calls)
    return f


def load(dirs):
    runs, items = [], []
    for d in dirs:
        for g in sorted(d.glob("*/grades.json")):
            run = g.parent
            gr, meta, f = json.loads(g.read_text()), json.loads((run / "meta.json").read_text()), facts(run)
            model = gr["model"].split("/")[-1]
            if meta.get("agent") == "claude":  # arms of the with/without-braina test
                model += " + braina" if meta.get("plugin", "on") == "on" else " without braina"
                env = meta.get("pyenv", "")
                model += ", empty env" if env == "empty" else ", libs installed" if env else ""
            tok = f.get("tokens") or {}
            turns = int(next(l.split(":")[1] for l in (Path(__file__).parents[1] / "cases" / meta["case"]
                                                       / "case.yaml").read_text().splitlines()
                             if l.startswith("max_turns")))
            runs.append({"model": model, "max_turns": turns, "provider": gr["model"].split("/")[0],
                         "case": gr["case"], "level": gr["level"], "base": gr["base"],
                         "success": gr["success"], "crit_pass": gr["critical"][0],
                         "crit_n": gr["critical"][1], "score": gr["score"],
                         "wall_min": meta["wall_s"] / 60, "exit": meta["exit"],
                         "steps": f.get("turns"), "tokens_in": tok.get("input"),
                         "status": f.get("status", ""), "mcp_calls": f["mcp_calls"],
                         "skill_calls": f["skill_calls"], "tool_calls": f["tool_calls"], "judge_usd": gr.get("judge_cost_usd", 0)})
            for it in gr["items"]:
                items.append({"model": model, "case": gr["case"], "level": gr["level"], **it})
    return pd.DataFrame(runs), pd.DataFrame(items)


def case_order(r):
    return sorted(r.case.unique(), key=lambda c: (c[0] == "P", c))


def fig_grid(r, out):
    """Case x model: cell colour = rubric score, mark = success."""
    models = list(r.groupby("model").success.mean().sort_values(ascending=False).index)
    cases = case_order(r)
    piv = r.pivot(index="case", columns="model", values="score").reindex(index=cases, columns=models)
    ok = r.pivot(index="case", columns="model", values="success").reindex(index=cases, columns=models)
    fig, ax = plt.subplots(figsize=(1.0 * len(models) + 2.2, 0.32 * len(cases) + 1.4))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("b", BLUES)
    im = ax.imshow(piv.to_numpy(float), cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(len(cases)):
        for j in range(len(models)):
            s, k = piv.iat[i, j], ok.iat[i, j]
            if pd.isna(s):
                ax.text(j, i, "–", ha="center", va="center", color=INK2)
                continue
            ax.text(j, i, ("✓ " if k else "✗ ") + f"{s:.2f}", ha="center", va="center",
                    fontsize=7.5, color="white" if s > 0.6 else INK)
    ax.set_xticks(range(len(models)), models, rotation=30, ha="right")
    ax.set_yticks(range(len(cases)), [f"{c}  ({r[r.case == c].level.iat[0]})" for c in cases])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([x - .5 for x in range(1, len(models))], minor=True)
    ax.set_yticks([y - .5 for y in range(1, len(cases))], minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.set_label("rubric score (weighted share of items passed)")
    cb.outline.set_visible(False)
    ax.set_title("Every run: ✓ all critical items pass, ✗ at least one fails", loc="left")
    fig.savefig(out / "fig1_runs.png")
    plt.close(fig)


def fig_levels(r, out):
    """Success rate per model, one panel per case level (small multiples)."""
    models = list(r.groupby("model").success.mean().sort_values(ascending=False).index)
    fig, axes = plt.subplots(1, 4, figsize=(10, 0.35 * len(models) + 1.2), sharey=True)
    for ax, lev in zip(axes, LEVELS):
        s = r[r.level == lev].groupby("model").success.agg(["sum", "count"]).reindex(models)
        y = range(len(models))
        ax.barh(y, s["sum"] / s["count"], color=SERIES[0], height=0.6)
        for yi, (k, n) in zip(y, s.to_numpy()):
            ax.text(k / n + 0.02, yi, f"{int(k)}/{int(n)}", va="center", fontsize=7.5, color=INK2)
        ax.set_xlim(0, 1.25)
        ax.set_xticks([0, .5, 1], ["0", "50%", "100%"])
        ax.grid(axis="x", color=GRID)
        ax.set_axisbelow(True)
        ax.set_title(f"{lev} ({s['count'].max()} cases)", loc="left")
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(len(models)), models)
    axes[0].invert_yaxis()
    fig.suptitle("Share of cases solved (all critical items pass), by how much the prompt specifies",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig2_levels.png")
    plt.close(fig)


def fig_layers(it, out, models):
    """Pass rate per rubric layer and model."""
    p = it.groupby(["model", "layer"])["pass"].mean().unstack().reindex(index=models, columns=LAYERS)
    fig, ax = plt.subplots(figsize=(5.5, 0.35 * len(models) + 1.2))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("b", BLUES)
    ax.imshow(p.to_numpy(float), cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(len(models)):
        for j in range(len(LAYERS)):
            v = p.iat[i, j]
            ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=8,
                    color="white" if v > 0.6 else INK)
    ax.set_xticks(range(len(LAYERS)), LAYERS)
    ax.set_yticks(range(len(models)), models)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Rubric items passed, by layer", loc="left")
    fig.savefig(out / "fig3_layers.png")
    plt.close(fig)


def fig_time(r, out, models):
    """Wall time per run (dots) and median (bar), log scale."""
    fig, ax = plt.subplots(figsize=(7, 0.4 * len(models) + 1.2))
    for i, m in enumerate(models):
        w = r[r.model == m]
        ax.scatter(w.wall_min, [i] * len(w), s=22, color=SERIES[0], alpha=0.55,
                   edgecolor="white", linewidth=0.8, zorder=3)
        ax.plot([w.wall_min.median()] * 2, [i - .3, i + .3], color=INK, linewidth=2, zorder=4)
    ax.axvline(60, color=INK2, linestyle=":", linewidth=1)
    ax.text(60, -0.7, " 1 h cap", color=INK2, fontsize=7.5, va="bottom")
    ax.set_xscale("log")
    ax.set_xticks([0.1, 1, 10, 60], ["6 s", "1 min", "10 min", "1 h"])
    ax.set_yticks(range(len(models)), models)
    ax.invert_yaxis()
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_title("Wall time per run (dots) and median (bar)", loc="left")
    fig.savefig(out / "fig4_time.png")
    plt.close(fig)


def md(df, **kw):
    return df.to_markdown(**kw)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r, it = load([Path(p) for p in sys.argv[2:]])
    if (out / "names.json").exists():
        names = json.loads((out / "names.json").read_text())
        r["model"], it["model"] = r.model.replace(names), it.model.replace(names)
    r.to_csv(out / "runs.csv", index=False)
    it.to_csv(out / "items.csv", index=False)
    models = list(r.groupby("model").success.mean().sort_values(ascending=False).index)

    g = r.groupby("model")
    summ = pd.DataFrame({
        "provider": g.provider.first(),
        "runs": g.size(),
        "solved": g.success.sum().astype(int).astype(str) + "/" + g.size().astype(str),
        "critical items passed": (g.crit_pass.sum() / g.crit_n.sum()).map("{:.0%}".format),
        "mean score": g.score.mean().map("{:.2f}".format),
        "median time (min)": g.wall_min.median().map("{:.1f}".format),
        "runs ≥ 1 h": g.wall_min.apply(lambda w: int((w >= 59.5).sum())),
        "median input tokens (k)": (g.tokens_in.median() / 1e3).map("{:.0f}".format),
        "no final answer": g.status.apply(lambda s: int((~s.isin(["ok", "success"])).sum())),
    }).reindex(models)
    tools = pd.DataFrame({
        "median tool calls": g.tool_calls.median().astype(int),
        "median braina MCP calls": g.mcp_calls.median().astype(int),
        "runs with a braina call": (g.mcp_calls.apply(lambda c: (c > 0).mean())).map("{:.0%}".format),
        "runs loading a skill": (g.skill_calls.apply(lambda c: (c > 0).mean())).map("{:.0%}".format),
    }).reindex(models)
    lev = r.pivot_table(index="model", columns="level", values="success", aggfunc="sum") \
        .reindex(index=models, columns=LEVELS).astype(int)
    lev.columns = [f"{c} ({r[r.level == c].case.nunique()})" for c in LEVELS]
    lay = it.groupby(["model", "layer"])["pass"].mean().unstack() \
        .reindex(index=models, columns=LAYERS).map("{:.0%}".format)
    cases = case_order(r)
    per_case = r.pivot(index="case", columns="model", values="success") \
        .reindex(index=cases, columns=models).replace({True: "✓", False: "✗"}).fillna("–")
    per_case.insert(0, "level", [r[r.case == c].level.iat[0] for c in cases])
    per_case["solved by"] = r.groupby("case").success.sum().reindex(cases).astype(int)
    kind = it.groupby(["model", "kind"])["pass"].mean().unstack().reindex(models).map("{:.0%}".format)
    crit = it[(it.weight == "critical") & ~it["pass"]]

    def cause(row):
        if row.success:
            return None
        if row.wall_min >= 59.5:
            return "stopped: 1 h cap"
        if str(row.status).startswith("error"):
            return "stopped: provider error"
        if row.steps is not None and row.steps >= row.max_turns:
            return "stopped: step limit"
        failed = crit[(crit.model == row.model) & (crit.case == row.case)].layer
        return "wrong " + min(failed, key=LAYERS.index)
    r["cause"] = r.apply(cause, axis=1)
    causes = r.dropna(subset=["cause"]).pivot_table(index="model", columns="cause", values="case",
                                                     aggfunc="count", fill_value=0).reindex(models).fillna(0).astype(int)
    causes = causes[sorted(causes.columns, key=lambda c: (
        (0, c) if c.startswith("stopped") else (1, LAYERS.index(c.split()[-1]))))]
    top = crit.groupby(["case", "id"]).size().sort_values(ascending=False).rename("models failing") \
        .head(15).reset_index().rename(columns={"id": "item"})

    (out / "tables.md").write_text("\n\n".join([
        "## Summary per model\n\n" + md(summ),
        "## Tool use\n\n" + md(tools),
        "## Why runs failed\n\nFirst failing critical layer, in the order " + ", ".join(LAYERS) +
        ", for runs that ended with an answer.\n\n" + md(causes),
        "## Cases solved per level\n\n" + md(lev),
        "## Items passed per layer\n\n" + md(lay),
        "## Items passed per grading kind\n\n" + md(kind),
        "## Cases solved, per case\n\n" + md(per_case),
        "## Critical items failed most often\n\n" + md(top, index=False),
        f"Judge: {it.shape[0]} items, judge cost ${r.judge_usd.sum():.2f} (API-price estimate).",
    ]) + "\n")
    fig_grid(r, out)
    fig_levels(r, out)
    fig_layers(it, out, models)
    fig_time(r, out, models)
    print(f"wrote {out}: {len(r)} runs, {len(it)} items")


if __name__ == "__main__":
    main()
