#!/usr/bin/env bash
# version: 0.10.0
# author: harry.ran
# Run from the target project root. Nothing is installed globally.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
installer=(bash "$root/scripts/install-to-project.sh" . --with-skills)
usage() { echo 'Usage: bash /path/to/wuxi-sdd/sdd.sh init [--dry-run] | doctor'; }

case "$*" in
  "init --dry-run") exec "${installer[@]}" --dry-run ;;
  init)
    "${installer[@]}" --quiet
    # A fresh installation is usable here before the base includes its files.
    rc=0
    "${installer[@]}" --doctor || rc=$?
    if [ "$rc" = 2 ]; then exit 0; fi
    exit "$rc" ;;
  doctor) exec "${installer[@]}" --doctor ;;
  -h|--help|help) usage ;;
  *) usage >&2; exit 1 ;;
esac
