#!/usr/bin/env bash
# Screen one change at a time against a pinned image. Only --run changes services.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
mode=dry-run
profile=
image=${IMAGE:-}
repeats=3
keep_last=0
out=${OUT_DIR:-$HOME/arcflash-phase1-receipts/$(date +%Y%m%d-%H%M%S)}
url=${HOST_URL:-http://127.0.0.1:8888}
bench=
cases=()
all=(diag-sessions0 graph-bucket-512 graph-bucket-1024 graphs-max-48 sse-pace-0
     roce-chunked-20m roce-spin-200ms roce-blocks-8 l2pf-rows-24 l2pf-rows-32
     forespark-0 depth-joint-1 pf-fp8-comm pf-acc16 idx-split-auto)

stage2=(prefill-even-2048 admit-coalesce-2 admit-coalesce-5 pf-16k)

usage() {
  cat <<'EOF'
Usage: phase1_knob_screen.sh --profile NAME --image TAG [--run | --dry-run] CASE... | all | stage2
       phase1_knob_screen.sh --list

IMAGE may supply the existing Docker tag. Dry-run is the default.
--repeats N    Probe each start N times (default 3).
--out DIR      Store receipts under DIR.
--url URL      Server base URL (default http://127.0.0.1:8888).
--bench-cmd EXE  Also run this executable per case with CASE and CASE_DIR.
--keep-last    Leave the last case running, skipping the closing baseline and recovery.
Use API_KEY for a bearer token or API_KEY=1 with API_KEY_FILE for server file auth.
Use stage2 with the quickwins image. Its pf-16k case consents to the larger workspace and prepares AOT variants.
FP8 cases require separate quality checks before adoption.
EOF
}

fail() { printf 'phase1: %s\n' "$*" >&2; exit 2; }
case_env() {
  overrides=()
  case "$1" in
    baseline) ;;
    diag-sessions0) overrides=(SESSIONS=0) ;;
    graph-bucket-512|graph-bucket-1024) overrides=("GRAPH_BUCKET=${1##*-}" PREPARE=1) ;;
    graphs-max-48) overrides=(GRAPHS_MAX=48) ;;
    sse-pace-0) overrides=(SSE_PACE=0) ;;
    roce-chunked-20m) overrides=(ROCE_CHUNKED_KB=20480) ;;
    roce-spin-200ms) overrides=(PLAN_SPIN_US=200000) ;;
    roce-blocks-8) overrides=(ROCE_BLOCKS=8) ;;
    l2pf-rows-24|l2pf-rows-32) overrides=("L2PF_ROWS=${1##*-}") ;;
    forespark-0) overrides=(FORESPARK=0) ;;
    depth-joint-1) overrides=(DEPTH_JOINT=1) ;;
    pf-fp8-comm) overrides=(MHC_PF_FP8_COMM=1) ;;
    pf-acc16) overrides=(FP8_ACC16=1) ;;
    prefill-even-2048) overrides=(PREFILL_EVEN_ROWS=2048) ;;
    admit-coalesce-2|admit-coalesce-5) overrides=("ADMIT_COALESCE_MS=${1##*-}") ;;
    pf-16k) overrides=(PF_16K=1 PF_16K_MEMORY_OK=1 PF_4K=0 PF_8K=0 PREFILL_ROWS=16256 PREFILL_CHUNK=16256 PREPARE=1) ;;
    idx-split-auto) overrides=(IDX_SPLIT=auto) ;;
    *) fail "unknown case $1" ;;
  esac
}

while (( $# )); do
  case "$1" in
    --list)
      for c in baseline "${all[@]}" "${stage2[@]}"; do case_env "$c"; printf '%-20s %s\n' "$c" "${overrides[*]}"; done
      exit 0 ;;
    --dry-run|--run) mode=${1#--} ;;
    --keep-last) keep_last=1 ;;
    --profile|--image|--repeats|--out|--url|--bench-cmd)
      [[ -n "${2:-}" && "$2" != --* ]] || fail "$1 requires a value"
      case "$1" in
        --profile) profile=$2 ;;
        --image) image=$2 ;;
        --repeats) repeats=$2 ;;
        --out) out=$2 ;;
        --url) url=$2 ;;
        --bench-cmd) bench=$2 ;;
      esac
      shift ;;
    -h|--help) usage; exit 0 ;;
    stage2) cases+=("${stage2[@]}") ;;
    all) cases+=("${all[@]}") ;;
    *) case_env "$1"; cases+=("$1") ;;
  esac
  shift
done
case "$profile" in
  turbo|quality|rb-quality|balanced|strict|sprint) ;;
  *) fail 'specify --profile with a built-in preset' ;;
esac
[[ -n "$image" && "$image" != -* && "$image" != *[[:space:]]* ]] || fail 'specify --image TAG or IMAGE'
[[ "$repeats" =~ ^[1-9][0-9]*$ ]] || fail '--repeats must be a positive integer'
(( ${#cases[@]} )) || fail 'specify a case or all'
common=("PROFILE=$profile" "IMAGE=$image" SCREEN_EXISTING_IMAGE=1)
sequence=(baseline)
for c in "${cases[@]}"; do
  if [[ "$c" != baseline ]]; then sequence+=("$c"); fi
done
if (( !keep_last )); then sequence+=(baseline); fi

# Re-enumerate baseline assets after a graph or workspace experiment, even after failure.
assets_dirty=0
restore=0
restart() {
  local name=$1
  case_env "$name"
  if [[ "$name" == graph-bucket-* || "$name" == pf-16k ]]; then
    assets_dirty=1
  elif (( assets_dirty )); then
    overrides+=(PREPARE=1)
  else
    overrides+=(PREPARE=0)
  fi
  if [[ "$mode" == dry-run ]]; then
    printf '%s: ./stop.sh && env ' "$name"
    printf '%q ' "${common[@]}" "${overrides[@]}"
    printf './start.sh (x%s probes)\n' "$repeats"
  else
    docker image inspect "$image" >/dev/null || return 1
    restore=1
    env "${common[@]}" ./stop.sh || return 1
    env "${common[@]}" "${overrides[@]}" ./start.sh || return 1
  fi
  if [[ "$name" != graph-bucket-* && "$name" != pf-16k ]]; then assets_dirty=0; fi
  if [[ "$name" == baseline ]]; then restore=0; fi
}

cleanup() {
  local rc=$?
  trap - EXIT INT TERM
  if (( restore && !keep_last )); then
    echo 'Restoring baseline' >&2
    restart baseline >"$out/restore.log" 2>&1 || { echo 'Baseline restart failed' >&2; rc=1; }
  fi
  exit "$rc"
}

probe() (
  # Isolate local.sh defaults so they never leak into subsequent restarts.
  export PROFILE="$profile" IMAGE="$image"
  source ./scripts/config.sh || exit 1
  export API_KEY API_KEY_FILE
  python3 tools/phase1_probe.py "$url" "$1" "$repeats"
)

run_case() {
  local name=$1 dir=$2
  mkdir -p "$dir" || return 1
  restart "$name" >"$dir/start.log" 2>&1 || return 1
  probe "$dir" 2>&1 | tee "$dir/probe.log" || return 1
  docker logs --tail 800 "${CONTAINER_NAME:-dsv41-1017-exl3-tf}" 2>&1 |
    grep -Ei 'graph|evict|capture|session|mirror|roce' | tail -n 80 >"$dir/graph_and_sched.log" || true
  if [[ -n "$bench" ]]; then
    CASE="$name" CASE_DIR="$dir" "$bench" 2>&1 | tee "$dir/bench.log" || return 1
  fi
}

if [[ "$mode" == dry-run ]]; then
  for c in "${sequence[@]}"; do restart "$c"; done
  exit 0
fi
docker image inspect "$image" >/dev/null || fail "missing local image $image"
mkdir -p "$out"
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
failed=0
for i in "${!sequence[@]}"; do
  c=${sequence[i]}
  dir=$(printf '%s/%02d-%s' "$out" "$i" "$c")
  if run_case "$c" "$dir"; then
    status=ok
  else
    status=failed
    failed=1
  fi
  printf '%s\t%s\t%s\n' "$c" "$status" "$dir" | tee -a "$out/status.tsv"
done
exit "$failed"
