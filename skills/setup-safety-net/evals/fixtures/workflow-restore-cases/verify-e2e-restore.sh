#!/usr/bin/env bash
set -euo pipefail

workflow="${1:?usage: verify-e2e-restore.sh <workflow-file>}"
tmp_dir="$(mktemp -d)"
mutation_script="$tmp_dir/mutation-run.sh"

cleanup() {
  rm -rf "$tmp_dir"
}
trap cleanup EXIT

awk '
  /^      - name: Run mutation tests$/ { in_step = 1; next }
  in_step && /^        run: \|$/ { in_run = 1; next }
  in_run && /^      - name:/ { exit }
  in_run {
    if ($0 ~ /^          /) {
      sub(/^          /, "")
      print
      next
    }
    if ($0 ~ /^[[:space:]]*$/) {
      print
      next
    }
    exit
  }
' "$workflow" > "$mutation_script"

if [[ ! -s "$mutation_script" ]]; then
  echo "Could not extract the mutation run block" >&2
  exit 1
fi

run_case() {
  local mutation_exit="$1"
  local expected_exit="$2"
  local case_dir="$tmp_dir/case-$mutation_exit"
  local actual_exit=0

  mkdir -p "$case_dir/project/e2e" "$case_dir/bin" "$case_dir/runner-temp"
  printf 'restore me\n' > "$case_dir/project/e2e/restore-check.txt"
  cat > "$case_dir/bin/npm" <<'SH'
#!/usr/bin/env bash
set -euo pipefail

if [[ "$*" != "run mutation" ]]; then
  exit 91
fi

if [[ -d e2e ]]; then
  printf 'present\n' > "$RESTORE_OBSERVATION"
else
  printf 'absent\n' > "$RESTORE_OBSERVATION"
fi
exit "$MUTATION_EXIT"
SH
  chmod +x "$case_dir/bin/npm"

  if (
    cd "$case_dir/project"
    PATH="$case_dir/bin:$PATH" \
      RUNNER_TEMP="$case_dir/runner-temp" \
      GITHUB_RUN_ID="restore-test" \
      GITHUB_RUN_ATTEMPT="1" \
      RESTORE_OBSERVATION="$case_dir/during-mutation" \
      MUTATION_EXIT="$mutation_exit" \
      bash "$mutation_script"
  ); then
    actual_exit=0
  else
    actual_exit="$?"
  fi

  if [[ "$actual_exit" != "$expected_exit" ]]; then
    echo "Expected exit $expected_exit, got $actual_exit" >&2
    return 1
  fi
  if [[ "$(cat "$case_dir/during-mutation")" != "absent" ]]; then
    echo "e2e/ was not moved during mutation" >&2
    return 1
  fi
  if [[ ! -f "$case_dir/project/e2e/restore-check.txt" ]]; then
    echo "e2e/ was not restored after mutation" >&2
    return 1
  fi
  if [[ -e "$case_dir/runner-temp/safety-net-e2e-restore-test-1" ]]; then
    echo "the temporary e2e backup remains after mutation" >&2
    return 1
  fi
}

run_case 0 0
run_case 23 23
printf 'e2e/ was restored after successful and failed mutation runs\n'
