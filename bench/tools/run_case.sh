#!/usr/bin/env bash
# Run one bench case headless.
#
#   bench/tools/run_case.sh bench/cases/B1_oinfo_full [label] [model]
#
# model: a Claude model id (default claude-opus-5-5) runs Claude Code;
#        provider/model (e.g. blablador/alias-large) runs OpenCode;
#        hermes/provider/model (e.g. hermes/albert/gpt-oss-120b) runs Hermes Agent.
#
# BENCH_PLUGIN=off runs without braina (default on): for Claude Code the
# plugin is disabled, for OpenCode the braina MCP server and skills are left
# out. The research-desk plugin is always off, so braina is the only difference.
# BENCH_VARIANT=<id> picks an OpenCode model variant (reasoning effort),
# passed as provider/model#id; for Hermes it is passed as --reasoning <id>.
# Hermes runs use one profile per model and arm (bench-on-*/bench-off-*),
# copied from the template profiles bench-braina (braina MCP server + skills)
# and bench (terminal and file tools only); both have memory, session search
# and skill creation off. The case's max_turns is written into the profile. bench/models.json maps model ids to the model
# actually served (filled by hand); both are recorded in meta.json.
# BENCH_PYENV=<venv> puts that Python environment first on PATH, for both
# agents (used to give runs with and without braina the same libraries).
# BENCH_PYENV=empty creates a fresh environment for this run with only
# Python and pip, so anything the agent installs stays in it and cannot
# reach the next run. BENCH_PYENV=libs does the same with the bench
# libraries installed (bench/tools/pyenv-libs.txt).
#
# The agent works in $BENCH_RUN_ROOT/<label>/<case>/work (default
# ~/.cache/braina-bench), outside the repo, so it does not read braina's
# CLAUDE.md. The transcript, a readable transcript.md and a copy of work/
# go to bench/results/<label>/<case>/. Run a build first.
set -u
REPO=$(cd "$(dirname "$0")/../.." && pwd)
case_dir=$(cd "$1" && pwd)
model=${3:-claude-opus-5-5}
case $model in hermes/*) agent=hermes ;; */*) agent=opencode ;; *) agent=claude ;; esac
label=${2:-$(echo "$model" | tr '/' '_')-$(date +%F)}
name=$(basename "$case_dir")
yq() { grep -E "^$1:" "$case_dir/case.yaml" | sed "s/^$1: *//"; }
base=$(yq base); turns=$(yq max_turns)
inputs=$(yq inputs | tr -d '[],')

root=${BENCH_RUN_ROOT:-$HOME/.cache/braina-bench}
mkdir -p "$root"; root=$(cd "$root" && pwd)
case $root/ in "$REPO"/*) echo "BENCH_RUN_ROOT must be outside the repo" >&2; exit 2 ;; esac
work=$root/$label/$name/work
out=$REPO/bench/results/$label/$name
rm -rf "$work" "$out"; mkdir -p "$work" "$out"
for f in $inputs; do cp "$REPO/bench/build/$base/data/$f" "$work/"; done
cd "$work"

# Same sentence for every case and every agent, so that the judge finds
# all scripts and outputs in work/.
prompt="$(cat "$case_dir/prompt.md")

Work only in the current directory: write every script, figure and output file here, not in parent or temporary folders."

plugin=${BENCH_PLUGIN:-on}
# Agents can always call the system Python and pip install --user. Give
# every run its own user site, so nothing reaches ~/.local and packages
# installed there (by the user or by an earlier run) are not visible.
export PYTHONUSERBASE=$root/$label/$name/userbase
rm -rf "$PYTHONUSERBASE"
pyenv=${BENCH_PYENV:-}
if [ "$pyenv" = empty ] || [ "$pyenv" = libs ]; then
  kind=$pyenv; pyenv=$root/$label/$name/venv
  rm -rf "$pyenv"
  uv venv -q --python 3.12 "$pyenv" && VIRTUAL_ENV=$pyenv uv pip install -q pip
  if [ "$kind" = libs ]; then
    VIRTUAL_ENV=$pyenv uv pip install -q -r "$REPO/bench/tools/pyenv-libs.txt" || exit 3
  fi
fi
if [ -n "$pyenv" ]; then
  export VIRTUAL_ENV=$pyenv PATH=$pyenv/bin:$PATH
fi
if [ "$plugin" = off ]; then
  settings='{"enabledPlugins":{"braina@braina-plugins":false,"research-desk@synced":false}}'
else
  settings='{"enabledPlugins":{"research-desk@synced":false}}'
fi

case $agent in
  claude) agent_version=$(claude --version 2>/dev/null | head -1) ;;
  opencode) agent_version=$(opencode --version 2>/dev/null | head -1) ;;
  hermes) agent_version=$(hermes --version 2>/dev/null | head -1 | cut -d' ' -f1-3) ;;
esac
served=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get(sys.argv[2],''))" \
  "$REPO/bench/models.json" "${model#hermes/}" 2>/dev/null)
start=$(date +%s)
if [ $agent = claude ]; then
  timeout 3600 claude -p --output-format stream-json --verbose --settings "$settings" \
    --model "$model" --permission-mode acceptEdits --max-turns "$turns" \
    --allowedTools 'Bash Read Write Edit Glob Grep NotebookEdit Skill mcp__plugin_braina_braina__*' \
    --disallowedTools 'mcp__claude_ai_*' \
    <<< "$prompt" > "$out/transcript.jsonl" 2> "$out/stderr.log"
  code=$?
elif [ $agent = opencode ]; then
  # Same tools as the Claude Code plugin: the braina MCP server and the five
  # braina skills only. codemode=false exposes each tool as a direct call.
  mkdir -p .opencode
  if [ "$plugin" = off ]; then
    cat > .opencode/opencode.json <<EOF
{
  "\$schema": "https://opencode.ai/config.json",
  "permissions": [{"action": "skill", "resource": "*", "effect": "deny"}],
  "agents": {"build": {"steps": $turns}}
}
EOF
  else
  cat > .opencode/opencode.json <<EOF
{
  "\$schema": "https://opencode.ai/config.json",
  "mcp": {"servers": {"braina": {
    "type": "local",
    "command": ["uv", "run", "--script", "$REPO/plugin/mcp/braina_mcp.py"],
    "codemode": false
  }}},
  "skills": ["$REPO/plugin/skills"],
  "permissions": [
    {"action": "skill", "resource": "*", "effect": "deny"},
    {"action": "skill", "resource": "orientation", "effect": "allow"},
    {"action": "skill", "resource": "frites-connectivity", "effect": "allow"},
    {"action": "skill", "resource": "hoi-metrics", "effect": "allow"},
    {"action": "skill", "resource": "workflows", "effect": "allow"},
    {"action": "skill", "resource": "check", "effect": "allow"}
  ],
  "agents": {"build": {"steps": $turns}}
}
EOF
  fi
fi
if [ $agent = hermes ]; then
  hm=${model#hermes/}; hprov=${hm%%/*}; hmodel=${hm#*/}
  case $hprov in
    albert) hprov=custom:Albert.api.etalab.gouv.fr ;;
  esac
  tmpl=bench; [ "$plugin" = on ] && tmpl=bench-braina
  prof=bench-$plugin-$(echo "$hm" | tr 'A-Z' 'a-z' | tr -c 'a-z0-9\n' '-' | cut -c1-40)
  hh=$HOME/.hermes/profiles
  [ -d "$hh/$prof" ] || hermes profile create "$prof" --no-skills --no-alias \
    --description "braina bench: $hm, braina $plugin" > /dev/null || exit 4
  rm -rf "$hh/$prof/skills"/*
  # braina skills are copied into the throw-away profile, never linked: Hermes's
  # skill_manage can edit skills, and an agent once patched the repo's own copy.
  if [ "$plugin" = on ]; then cp -r "$REPO/plugin/skills"/* "$hh/$prof/skills"/; fi
  sed "s/^  max_turns: .*/  max_turns: $turns/" "$hh/$tmpl/config.yaml" > "$hh/$prof/config.yaml"
  # Hermes puts its own folders first on the shell tool's PATH; bash reads
  # BASH_ENV at start and puts the bench environment back in front.
  if [ -n "$pyenv" ]; then
    export BENCH_VENV=$pyenv BASH_ENV=$root/$label/$name/bashenv
    printf '%s\n' 'case ":$PATH:" in ":$BENCH_VENV/bin:"*) ;; *) export PATH="$BENCH_VENV/bin:$PATH" ;; esac' > "$BASH_ENV"
  fi
  timeout 3600 hermes -p "$prof" -z "$prompt" -m "$hmodel" --provider "$hprov" \
    ${BENCH_VARIANT:+--reasoning "$BENCH_VARIANT"} --ignore-rules --usage-file "$out/usage.json" \
    > "$out/final.txt" 2> "$out/stderr.log"
  code=$?
  sid=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('session_id',''))" "$out/usage.json" 2>/dev/null)
  if [ -n "$sid" ]; then
    hermes -p "$prof" sessions export --format jsonl --session-id "$sid" "$out/transcript.jsonl" --yes > /dev/null 2>&1
  else  # killed before usage.json: the latest session started in this work folder
    hermes -p "$prof" sessions export --format jsonl --cwd "$work" "$out/all.jsonl" --yes > /dev/null 2>&1
    python3 -c "import json,sys;l=[json.loads(x) for x in open(sys.argv[1]) if x.strip()];l.sort(key=lambda d:d.get('started_at') or 0);print(json.dumps(l[-1]) if l else '')" \
      "$out/all.jsonl" > "$out/transcript.jsonl" 2>/dev/null; rm -f "$out/all.jsonl"
  fi
  [ -s "$out/transcript.jsonl" ] || : > "$out/transcript.jsonl"
elif [ $agent = opencode ]; then
  timeout 3600 opencode run --standalone --format json --auto --archived \
    --model "$model${BENCH_VARIANT:+#$BENCH_VARIANT}" --title "bench $label $name" "$prompt" \
    > "$out/transcript.jsonl" 2> "$out/stderr.log"
  code=$?
fi
secs=$(( $(date +%s) - start ))

# Agents sometimes install packages in their folder: keep only their own files.
rsync -a --exclude '.*/' --exclude venv --exclude __pycache__ --exclude site-packages \
  "$work/" "$out/work/"
# and folders filled by pip install --target (they hold *.dist-info entries)
find "$out/work" -name '*.dist-info' -prune -printf '%h\n' 2>/dev/null | sort -u | xargs -r rm -rf
cat > "$out/meta.json" <<EOF
{"case": "$name", "label": "$label", "agent": "$agent", "model": "$model",
 "variant": "${BENCH_VARIANT:-}", "served_model": "$served", "agent_version": "$agent_version",
 "plugin": "$plugin", "pyenv": "${BENCH_PYENV:-}", "exit": $code, "wall_s": $secs, "date": "$(date -Iseconds)",
 "plugin_commit": "$(git -C "$REPO" rev-parse --short HEAD)"}
EOF
uv run -q "$REPO/bench/tools/transcript.py" "$out" > /dev/null || echo "$name: transcript.md failed" >&2
echo "$name $agent $model exit=$code secs=$secs" | tee -a "$REPO/bench/results/$label/done.log"
