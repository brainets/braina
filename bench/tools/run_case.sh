#!/usr/bin/env bash
# Run one bench case headless with Claude Code.
#
#   bench/tools/run_case.sh bench/cases/B1_oinfo_full [label] [model]
#
# Writes bench/results/<label>/<case>/{transcript.jsonl,stderr.log,work/}.
# The agent starts in work/ with the case's input files. Run a build first.
set -u
REPO=$(cd "$(dirname "$0")/../.." && pwd)
case_dir=$(cd "$1" && pwd)
label=${2:-claude-$(date +%F)}
model=${3:-claude-opus-5-5}
name=$(basename "$case_dir")
yq() { grep -E "^$1:" "$case_dir/case.yaml" | sed "s/^$1: *//"; }
base=$(yq base); turns=$(yq max_turns)
inputs=$(yq inputs | tr -d '[],')

out=$REPO/bench/results/$label/$name
rm -rf "$out"; mkdir -p "$out/work"
for f in $inputs; do cp "$REPO/bench/build/$base/data/$f" "$out/work/"; done
cd "$out/work"

# Same sentence for every case and every harness, so that the judge finds
# all scripts and outputs in work/.
prompt="$(cat "$case_dir/prompt.md")

Work only in the current directory: write every script, figure and output file here, not in parent or temporary folders."

start=$(date +%s)
timeout 3600 claude -p --output-format stream-json --verbose \
  --model "$model" --permission-mode acceptEdits --max-turns "$turns" \
  --allowedTools 'Bash Read Write Edit Glob Grep NotebookEdit Skill mcp__plugin_braina_braina__*' \
  --disallowedTools 'mcp__claude_ai_*' \
  <<< "$prompt" > "$out/transcript.jsonl" 2> "$out/stderr.log"
echo "$name exit=$? secs=$(( $(date +%s) - start ))" | tee -a "$REPO/bench/results/$label/done.log"
