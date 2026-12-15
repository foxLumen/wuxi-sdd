#!/usr/bin/env bash
# version: 0.10.1
# author: harry.ran
# 把 SDD 插件的 .sdd 协议/模板/基线/脚本同步到消费仓库。幂等，可重复执行。
# 用 --with-skills 同步项目技能。
#
# 用法：
#   scripts/install-to-project.sh <target-repo> [--dry-run | --doctor | --quiet] [--with-skills]
#
# 布局：
#   LICENSE、THIRD_PARTY_NOTICES.md       -> <target>/.sdd/ 下同名文件
#   skills/INDEX.md                      -> <target>/.sdd/skills-INDEX.md
#   protocol/                            -> <target>/.sdd/protocol/
#   templates/workitem/                  -> <target>/.sdd/templates/workitem/
#   templates/worktree.conf.example      -> <target>/.sdd/worktree.conf      （仅首次；已存在不覆盖）
#   templates/agent-routing.yaml.example -> <target>/.sdd/agent-routing.yaml （仅首次；已存在不覆盖）
#   baselines/                           -> <target>/.sdd/baselines/
#   scripts/sdd-worktree.sh              -> <target>/.sdd/scripts/sdd-worktree.sh
#   adapters/cursor/AGENTS.md            -> <target>/.sdd/adapters-cursor-AGENTS.md
#   adapters/claude/CLAUDE.md            -> <target>/.sdd/adapters-claude-CLAUDE.md
#   adapters/antigravity/GEMINI.md       -> <target>/.sdd/adapters-antigravity-GEMINI.md
#   rules/AGENTS.md                      -> <target>/.sdd/rules-AGENTS.md
#   plugin.json                          -> <target>/.sdd/sdd-plugin.json
#   .gitignore                           追加 `.worktrees/`（缺失时）
#
# 不触碰：<target>/.sdd/constitution.md、<target>/.sdd/README.md、<target>/.cursor/rules/*、<target>/.agents/rules。
set -euo pipefail

PLUGIN="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET=""
DRY=0
WITH_SKILLS=0
DOCTOR=0
QUIET=0

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1; shift ;;
    --doctor) DOCTOR=1; shift ;;
    --quiet) QUIET=1; shift ;;
    --with-skills) WITH_SKILLS=1; shift ;;
    -h|--help) sed -n '2,26p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
    -*) echo "未知选项: $1" >&2; exit 1 ;;
    *) [ -z "$TARGET" ] && TARGET="$1" || { echo "多余参数: $1" >&2; exit 1; }; shift ;;
  esac
done

[ $((DRY+DOCTOR+QUIET)) -le 1 ] || { echo "Choose one of --dry-run, --doctor or --quiet" >&2; exit 1; }
[ -n "$TARGET" ] && [ -d "$TARGET" ] || { echo "用法: $0 <target-repo> [--dry-run | --doctor | --quiet] [--with-skills]" >&2; exit 1; }
TARGET="$(cd "$TARGET" && pwd -P)"
fail() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
top="$(git -C "$TARGET" rev-parse --show-toplevel 2>/dev/null)" || fail "目标必须是 Git 仓库"
[ "$top" = "$TARGET" ] || fail "请指定 Git 工作区根目录"
[ "$TARGET" != "$PLUGIN" ] || fail "不能安装到插件源目录"

# 先收集并检查全部写入位置，避免在遇到冲突前已覆盖部分文件。
sources=()
targets=()
changes=()
managed=()
detail() { if [ "$QUIET" = 0 ] && [ "$DOCTOR" = 0 ]; then echo "$@"; fi; }
check_target() {
  local dest="$1" part="$1"
  while [ "$part" != "$TARGET" ]; do
    [ ! -L "$part" ] || fail "目标路径经过软链接：$part"
    [ "$part" = "$dest" ] || [ ! -e "$part" ] || [ -d "$part" ] || fail "需要目录：$part"
    part="${part%/*}"
    [ -n "$part" ] || part=/
  done
  [ ! -e "$dest" ] || [ -f "$dest" ] || fail "需要普通文件：$dest"
}
copy() {
  local src="$1" dst="$2" rel="${2#"$TARGET"/}"
  check_target "$dst"
  [ -f "$src" ] && [ ! -L "$src" ] || fail "缺少源文件：$src"
  managed+=("$rel")
  if [ -f "$dst" ]; then
    if cmp -s "$src" "$dst" && { [ "$rel" != .sdd/scripts/sdd-worktree.sh ] || [ -x "$dst" ]; }; then
      detail "  =  $rel"
      return
    fi
    changes+=("$dst")
    detail "  ~  ${rel}（更新前备份）"
  else
    detail "  +  $rel"
  fi
  sources+=("$src")
  targets+=("$dst")
}

detail "wuxi-sdd -> $TARGET"
copy "$PLUGIN/LICENSE" "$TARGET/.sdd/LICENSE"
copy "$PLUGIN/THIRD_PARTY_NOTICES.md" "$TARGET/.sdd/THIRD_PARTY_NOTICES.md"
if [ "$WITH_SKILLS" = 1 ]; then
  count=0
  for d in "$PLUGIN"/skills/wuxi-sdd-*/; do
    [ -d "$d" ] || continue
    n="$(basename "$d")"
    copy "$d/SKILL.md" "$TARGET/.agents/skills/$n/SKILL.md"
    count=$((count+1))
  done
  [ "$count" = 15 ] || fail "技能目录不完整"
fi

copy "$PLUGIN/skills/INDEX.md"            "$TARGET/.sdd/skills-INDEX.md"
for f in "$PLUGIN"/protocol/*.md; do copy "$f" "$TARGET/.sdd/protocol/$(basename "$f")"; done
for f in "$PLUGIN"/templates/workitem/*; do [ -f "$f" ] && copy "$f" "$TARGET/.sdd/templates/workitem/$(basename "$f")"; done
for f in "$PLUGIN"/templates/*.example; do [ -f "$f" ] && copy "$f" "$TARGET/.sdd/templates/$(basename "$f")"; done
for f in "$PLUGIN"/baselines/*.md; do copy "$f" "$TARGET/.sdd/baselines/$(basename "$f")"; done
copy "$PLUGIN/scripts/sdd-worktree.sh"    "$TARGET/.sdd/scripts/sdd-worktree.sh"
copy "$PLUGIN/adapters/cursor/AGENTS.md"       "$TARGET/.sdd/adapters-cursor-AGENTS.md"
copy "$PLUGIN/adapters/claude/CLAUDE.md"       "$TARGET/.sdd/adapters-claude-CLAUDE.md"
[ -f "$PLUGIN/adapters/antigravity/GEMINI.md" ] && copy "$PLUGIN/adapters/antigravity/GEMINI.md" "$TARGET/.sdd/adapters-antigravity-GEMINI.md"
[ -f "$PLUGIN/rules/AGENTS.md" ] && copy "$PLUGIN/rules/AGENTS.md" "$TARGET/.sdd/rules-AGENTS.md"
copy "$PLUGIN/plugin.json"                     "$TARGET/.sdd/sdd-plugin.json"

check_target "$TARGET/.sdd/worktree.conf"
if [ -e "$TARGET/.sdd/worktree.conf" ]; then
  detail "  -  .sdd/worktree.conf 已存在，保留（对照 .sdd/templates/worktree.conf.example 检查新增项）"
  managed+=(".sdd/worktree.conf")
else
  copy "$PLUGIN/templates/worktree.conf.example" "$TARGET/.sdd/worktree.conf"
  if ! git -C "$TARGET" show-ref --verify --quiet refs/heads/master; then
    detail "  WARN: 未找到本地 master 分支。创建工作区前，请在 .sdd/worktree.conf 中将 SDD_BASE_BRANCH 设为实际集成分支。"
  fi
fi

check_target "$TARGET/.sdd/agent-routing.yaml"
if [ -e "$TARGET/.sdd/agent-routing.yaml" ]; then
  detail "  -  .sdd/agent-routing.yaml 已存在，保留（对照 .sdd/templates/agent-routing.yaml.example 检查新增项）"
  managed+=(".sdd/agent-routing.yaml")
else
  copy "$PLUGIN/templates/agent-routing.yaml.example" "$TARGET/.sdd/agent-routing.yaml"
  detail "     ↑ 可按平台/项目绑定 coder / reviewer / browser_verifier 子智能体"
fi

check_target "$TARGET/.gitignore"
ignore=0
if [ ! -e "$TARGET/.gitignore" ] || ! grep -qxF '.worktrees/' "$TARGET/.gitignore"; then
  ignore=1
  detail "  +  .gitignore (.worktrees/)"
  if [ -f "$TARGET/.gitignore" ]; then changes+=("$TARGET/.gitignore"); fi
fi
if [ "$DRY" = 1 ]; then echo "预演完成，未写入文件。"; exit 0; fi
if [ "$DOCTOR" = 1 ]; then
  export GIT_OPTIONAL_LOCKS=0
  # Reuse the install plan, including symlink checks, without changing the project.
  if [ "${#targets[@]}" -gt 0 ]; then
    for dst in "${targets[@]}"; do echo "  !  ${dst#"$TARGET"/}"; done
    fail "Missing or changed files. Run init --dry-run. 请预演并检查以上文件。"
  fi
  if [ "$WITH_SKILLS" = 1 ]; then
    echo "OK  .sdd/ + $count project skills in .agents/skills/"
  else
    echo "OK  .sdd/ (project files only)"
  fi
  # Use this package's parser, never execute files from the target.
  base="$(cd "$TARGET" && bash "$PLUGIN/scripts/sdd-worktree.sh" base)" || exit 1
  ref="refs/heads/$base"
  git -C "$TARGET" show-ref --verify --quiet "$ref" ||
    fail "Missing local branch '$base'. 请核对 .sdd/worktree.conf 中的 SDD_BASE_BRANCH。"
  echo "OK  SDD_BASE_BRANCH=$base"
  # git diff alone misses untracked files. Check the actual tree too.
  tree="$(git -C "$TARGET" ls-tree -r --name-only "$ref" -- "${managed[@]}")" || exit 1
  missing=0
  tree=$'\n'"$tree"$'\n'
  for rel in "${managed[@]}"; do
    if [[ "$tree" != *$'\n'"$rel"$'\n'* ]]; then
      missing=$((missing+1))
      last="$rel"
    fi
  done
  if [ "$missing" -gt 0 ]; then
    if [ "$missing" = 1 ]; then
      echo "WARN  $base lacks $last. 基线缺少这个文件。"
    else
      echo "WARN  $base lacks $missing files. 基线缺少 $missing 个文件。"
    fi
    echo "Installed here. Include the files in $base or install separately in new worktrees."
    echo "当前项目已装好。新工作区需另装，或先将安装文件纳入 ${base}。"
    exit 2
  fi
  rc=0
  git -C "$TARGET" diff --no-ext-diff --no-textconv --quiet "$ref" -- "${managed[@]}" || rc=$?
  if [ "$rc" = 1 ]; then
    echo "WARN  $base differs from the local installation. 新工作区将使用基线中的版本。"
    exit 2
  fi
  [ "$rc" = 0 ] || fail "Could not compare project files with $base."
  echo "OK  Worktree files match $base. 基线包含当前安装文件。"
  exit 0
fi

if [ "${#changes[@]}" -gt 0 ]; then
  gitdir="$(git -C "$TARGET" rev-parse --absolute-git-dir)"
  backup="$(mktemp -d "$gitdir/wuxi-sdd-backup.XXXXXXXX")"
  echo "备份目录：$backup"
  for dst in "${changes[@]}"; do
    save="$backup/${dst#"$TARGET"/}"
    mkdir -p "$(dirname "$save")"
    cp -p "$dst" "$save"
  done
fi
tmp=""
trap 'if [ -n "$tmp" ]; then rm -f "$tmp"; fi' EXIT
for ((i=0; i<${#targets[@]}; i++)); do
  dst="${targets[i]}"
  mkdir -p "$(dirname "$dst")"
  tmp="$(mktemp "$dst.XXXXXXXX")"
  cp "${sources[i]}" "$tmp"
  if [ "$dst" = "$TARGET/.sdd/scripts/sdd-worktree.sh" ]; then chmod 755 "$tmp"; else chmod 644 "$tmp"; fi
  mv -f "$tmp" "$dst"
  tmp=""
done
if [ "$ignore" = 1 ]; then
  dst="$TARGET/.gitignore"
  tmp="$(mktemp "$dst.XXXXXXXX")"
  if [ -f "$dst" ]; then cp -p "$dst" "$tmp"; else chmod 644 "$tmp"; fi
  printf '\n# ===== SDD worktrees =====\n.worktrees/\n' >> "$tmp"
  mv -f "$tmp" "$dst"
  tmp=""
fi

detail "检查消费侧 SDD 资产中的本机路径与旧占位符："
scan=("$TARGET/.sdd")
for p in "$TARGET/.agents/skills"/wuxi-sdd-* "$TARGET/.agents/plugins/wuxi-sdd" "$TARGET/.cursor/rules"; do
  if [ -d "$p" ] && [ ! -L "$p" ]; then scan+=("$p"); fi
done
pattern='/Users/[A-Za-z0-9]|/home/[a-z]|~/[A-Za-z]|\{feature-name\}'
if command -v rg >/dev/null 2>&1; then
  scanner=(rg --no-config --no-ignore --hidden -l -e "$pattern" --)
else
  scanner=(grep -Erl -e "$pattern" --)
fi
rc=0
"${scanner[@]}" "${scan[@]}" || rc=$?
case "$rc" in
  0) echo "请人工核查以上文件。" >&2 ;;
  1) detail "无匹配。" ;;
  *) fail "文件已安装，但扫描失败（退出码 ${rc}）。" ;;
esac
detail "完成。请检查 .sdd/worktree.conf 和 .sdd/agent-routing.yaml。"
