#!/usr/bin/env bash
# version: 1.0.1
# author: harry.ran
# plugin-version: 0.11.1
# Keep the caller's worktree as cwd. Resolve shared files relative to this tool.
set -euo pipefail
unset CDPATH

fail() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
usage() { echo 'Usage: sdd-resolve.sh path <resource> | worktree <command> [args...]'; }
case "${1:-}" in
  path) [ "$#" = 2 ] || { usage >&2; exit 1; }; rel="$2" ;;
  worktree) [ "$#" -ge 2 ] || { usage >&2; exit 1; }; rel=scripts/sdd-worktree.sh ;;
  -h|--help|help) usage; exit 0 ;;
  *) usage >&2; exit 1 ;;
esac
case "$rel" in
  protocol/*|baselines/*|templates/*|scripts/sdd-worktree.sh|LICENSE|THIRD_PARTY_NOTICES.md) ;;
  *) fail "无效的共享资源：$rel" ;;
esac
case "/$rel/" in
  *//*|*/./*|*/../*|*[!a-zA-Z0-9_./-]*) fail "无效的资源路径：$rel" ;;
esac

root="$(git rev-parse --show-toplevel 2>/dev/null)" || fail '请在项目 Git 工作区内执行'
shared="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
project="$root/.sdd/$rel"
resource="$shared/$rel"

# A missing override falls back to the loaded skill. A broken or redirected one
# must not silently select another version or execute a file outside the tree.
part="$project"
while [ "$part" != "$root" ]; do
  [ ! -L "$part" ] || fail "项目资源路径经过软链接：.sdd/$rel"
  [ "$part" = "$project" ] || [ ! -e "$part" ] || [ -d "$part" ] || fail "需要目录：$part"
  part="${part%/*}"
  [ -n "$part" ] || part=/
done
if [ -e "$project" ]; then resource="$project"; fi
[ -f "$resource" ] && [ -r "$resource" ] || fail "共享资源不存在或不可读：$rel"
if [ "$1" = path ]; then
  printf '%s\n' "$resource"
  exit 0
fi

shift
version="$(sed -n '2s/^# version: //p;2q' "$resource")"
case "$version" in
  0.10.*|0.11.0) fail "工作区脚本 $version 已过期，请运行 doctor 并核对 .sdd/scripts/sdd-worktree.sh" ;;
esac
matches_package() {
  # In a standalone install the two paths name the same file. Compare against
  # the shipped digest instead. This detects edits, not the origin of the package.
  if [ "$shared" != "$root/.sdd" ]; then
    cmp -s "$resource" "$shared/$rel"
    return
  fi
  local sum checksum="$shared/scripts/sdd-worktree.sha256"
  [ -f "$checksum" ] && [ ! -L "$checksum" ] || return 1
  if command -v sha256sum >/dev/null 2>&1; then
    sum="$(sha256sum < "$resource")" || return 1
  else
    sum="$(shasum -a 256 < "$resource")" || return 1
  fi
  [ "${sum%% *}" = "$(cat "$checksum")" ]
}
if [ "$resource" = "$project" ] && ! matches_package; then
  [ "${SDD_TRUST_PROJECT_SCRIPT:-0}" = 1 ] ||
    fail '检测到项目自定义 .sdd/scripts/sdd-worktree.sh。审阅可信后仅为本次命令设置 SDD_TRUST_PROJECT_SCRIPT=1。'
fi
export SDD_RESOLVE="$shared/scripts/sdd-resolve.sh"
exec bash "$resource" "$@"
