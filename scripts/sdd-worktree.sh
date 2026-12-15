#!/usr/bin/env bash
# version: 0.10.0
# author: harry.ran
# SDD 工作区隔离助手：每个 workitem = 一个 feature 分支 + 一个独立 git worktree。
# 兼容多 Agent（Antigravity / Orca / Codex / Pi / DeepSeek / Cursor / Claude）工作区与四元组解耦。
#
# 用法：
#   .sdd/scripts/sdd-worktree.sh create <slug> [--base <branch>] [--branch <name>] [--dir <root-dir>] [--name <workspace-name>] [--no-sync]
#   .sdd/scripts/sdd-worktree.sh adopt  <slug> [--name <workspace-name>] [--base <branch>] [--branch <name>] [--no-sync]
#   .sdd/scripts/sdd-worktree.sh check  [<slug>]          # 当前目录是否为合法隔离工作区（exit 0/1）
#   .sdd/scripts/sdd-worktree.sh status                    # 全部 worktree / 名称 / 分支 / 脏文件 / 关联 workitem [phase:status]
#   .sdd/scripts/sdd-worktree.sh base                      # 检查工作区目录并输出实际基线
#   .sdd/scripts/sdd-worktree.sh sync   [<slug>]          # 同步 .sdd/worktree.conf 声明的未跟踪本地文件
#   .sdd/scripts/sdd-worktree.sh rebase <slug> [--onto <new-base>]  # 变基到 base_branch 或重挂上游分支
#   .sdd/scripts/sdd-worktree.sh merge  <slug> [--strategy merge|ff|squash] [--rebase] [--keep-worktree] [--remove-external] [--message <msg>]
#   .sdd/scripts/sdd-worktree.sh remove <slug> [--force] [--delete-branch] [--merged] [--remove-external]
#   .sdd/scripts/sdd-worktree.sh prune                     # 清理已删除目录的 worktree 记录 + 孤儿目录提示
#
# 约定（可在 .sdd/worktree.conf 覆盖）：
#   SDD_WORKTREE_DIR=.worktrees        worktree 根目录（相对主检出根，或 @sibling/... / @home/...；仓库内须在 .gitignore）
#   SDD_BASE_BRANCH=master             显式留空时跟随主检出当前分支
#   SDD_BRANCH_PREFIX=feat             分支前缀 → feat/<slug>
#   SDD_PROTECTED_BRANCHES="main master develop"   禁止在其上直接实现的分支（基线分支自动加入）
#   SDD_WORKTREE_SYNC="local/theme.json"    空格分隔；两端均忽略的普通文件，新建/纳管 worktree 后从主检出同步
#   SDD_WORKTREE_SYNC_MODE=symlink     symlink（仓库内相对路径）| copy（外部工作区与容器挂载自动强制 copy）
#
# 路径编码（厂商中立、零用户名泄漏）：
#   仓库内相对路径（.worktrees/<slug>）| @sibling/<rel> | @home/<rel> | @external/<basename>
# 例外放行（仅主检出纯文档/流程类改动）：SDD_ALLOW_MAIN=1 或 meta.yaml 写 isolation_override: "<原因>"。
# 协议见 .sdd/protocol/WORKSPACE_ISOLATION.md。项目无关；项目相关配置只在 .sdd/worktree.conf。
# 兼容 macOS 自带 bash 3.2：不用关联数组 / mapfile。
set -euo pipefail

SELF="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

log()  { printf '%s\n' "$*" >&2; }
die()  { log "ERROR: $*"; exit 1; }
hint() { printf '  %s\n' "$*" >&2; }

# ---------- 定位主检出 ----------
main_root() {
  # `git worktree list --porcelain` 首条 worktree 行即主检出
  git worktree list --porcelain 2>/dev/null | awk '/^worktree /{print substr($0,10); exit}'
}

cur_root() { git rev-parse --show-toplevel 2>/dev/null || true; }
cur_branch() { git symbolic-ref --quiet --short HEAD 2>/dev/null || echo "(detached)"; }

MAIN_ROOT="$(main_root)"
[ -n "$MAIN_ROOT" ] || die "当前目录不在 git 仓库内"
MAIN_ROOT="$(cd "$MAIN_ROOT" && pwd -P)"
MAIN_PARENT="$(dirname "$MAIN_ROOT")"

# ---------- 厂商中立双向路径编解码 ----------
encode_wt_path() { # <abs_path>
  local p="$1"
  [ -n "$p" ] || return 0
  if [ -d "$p" ]; then
    p="$(cd "$p" && pwd -P)"
  fi
  if [ "$p" = "$MAIN_ROOT" ]; then
    printf '.'
  elif [ "${p#"$MAIN_ROOT"/}" != "$p" ]; then
    printf '%s' "${p#"$MAIN_ROOT"/}"
  elif [ "$MAIN_PARENT" != "/" ] && [ "${p#"$MAIN_PARENT"/}" != "$p" ]; then
    printf '@sibling/%s' "${p#"$MAIN_PARENT"/}"
  elif [ -n "${HOME:-}" ] && [ "${p#"$HOME"/}" != "$p" ]; then
    printf '@home/%s' "${p#"$HOME"/}"
  else
    printf '@external/%s' "$(basename "$p")"
  fi
}

expand_wt_path() { # <encoded_or_rel_path>
  local val="$1" base line p parent_dir
  case "$val" in
    "") return 0 ;;
    ".") printf '%s' "$MAIN_ROOT" ;;
    @sibling/*) printf '%s/%s' "$MAIN_PARENT" "${val#@sibling/}" ;;
    @home/*)
      [ -n "${HOME:-}" ] || return 0
      printf '%s/%s' "$HOME" "${val#@home/}"
      ;;
    @antigravity/*)
      [ -n "${HOME:-}" ] || return 0
      printf '%s/.gemini/antigravity/worktrees/%s' "$HOME" "${val#@antigravity/}"
      ;;
    @external/*)
      base="${val#@external/}"
      while IFS= read -r line; do
        case "$line" in
          "worktree "*)
            p="$(cd "${line#worktree }" 2>/dev/null && pwd -P || true)"
            if [ -n "$p" ] && [ "$p" != "$MAIN_ROOT" ] && [ "$(basename "$p")" = "$base" ]; then
              printf '%s' "$p"
              return 0
            fi
            ;;
        esac
      done <<EOF
$(git -C "$MAIN_ROOT" worktree list --porcelain 2>/dev/null)
EOF
      ;;
    ../*)
      parent_dir="$(cd "$MAIN_ROOT/$(dirname "$val")" 2>/dev/null && pwd -P || true)"
      if [ -n "$parent_dir" ]; then
        printf '%s/%s' "$parent_dir" "$(basename "$val")"
      else
        printf '%s/%s' "$MAIN_ROOT" "$val"
      fi
      ;;
    /*) printf '%s' "$val" ;;
    *)  printf '%s/%s' "$MAIN_ROOT" "$val" ;;
  esac
}

# ---------- 读配置 ----------
SDD_WORKTREE_DIR=".worktrees"
SDD_BASE_BRANCH="master"
SDD_BRANCH_PREFIX="feat"
SDD_PROTECTED_BRANCHES="main master develop"
SDD_WORKTREE_SYNC=""
SDD_WORKTREE_SYNC_MODE="symlink"
CONF="$MAIN_ROOT/.sdd/worktree.conf"
# 配置仅作为数据读取，不对内容进行二次展开。
read_config() {
  local line key value seen=" " n=0
  local assignment='^[[:space:]]*(SDD_[A-Z_]+)[[:space:]]*=[[:space:]]*(.*)$'
  local quoted='^"([^"]*)"[[:space:]]*(#.*)?$'
  local single="^'([^']*)'[[:space:]]*(#.*)?$"
  local plain='^([^[:space:]#]*)[[:space:]]*(#.*)?$'
  local comment='^[[:space:]]*(#|$)'
  while IFS= read -r line || [ -n "$line" ]; do
    n=$((n+1))
    line="${line%$'\r'}"
    [[ "$line" =~ $comment ]] && continue
    [[ "$line" =~ $assignment ]] || die "worktree.conf 第 $n 行需要键值赋值"
    key="${BASH_REMATCH[1]}"; value="${BASH_REMATCH[2]}"
    case "$key" in
      SDD_WORKTREE_DIR|SDD_BASE_BRANCH|SDD_BRANCH_PREFIX|SDD_PROTECTED_BRANCHES|SDD_WORKTREE_SYNC|SDD_WORKTREE_SYNC_MODE) ;;
      *) die "worktree.conf 第 $n 行不支持该字段" ;;
    esac
    [[ "$seen" != *" $key "* ]] || die "重复字段 $key"
    seen="$seen$key "
    if [[ "$value" =~ $quoted || "$value" =~ $single || "$value" =~ $plain ]]; then
      value="${BASH_REMATCH[1]}"
    else
      die "worktree.conf 第 $n 行格式错误"
    fi
    case "$value" in
      *[!a-zA-Z0-9_./@+\ -]*) die "worktree.conf 第 $n 行包含不支持的字符" ;;
    esac
    printf -v "$key" '%s' "$value"
  done < "$CONF"
}
valid_slug() {
  [[ "$1" =~ ^[a-z0-9][a-z0-9._-]*$ ]] && [[ "$1" != *..* ]] || die "无效 slug"
}
valid_branch() {
  [[ "$1" != -* ]] && git check-ref-format "refs/heads/$1" >/dev/null || die "无效分支名"
}
safe_relative() {
  case "/$1/" in *'//'*|*'/../'*|*'/./'*|*/.[gG][iI][tT]/*) die "不允许此相对路径" ;; esac
}
no_links() {
  local current="$1" rest="$2"
  while [ -n "$rest" ]; do
    current="$current/${rest%%/*}"
    [ ! -L "$current" ] || die "路径经过软链接，已停止"
    [ "$rest" != "${rest#*/}" ] || break
    rest="${rest#*/}"
  done
}
check_worktree_dir() {
  local dir="$1"
  [[ "$dir" != *[[:cntrl:]]* ]] || die "工作区路径包含控制字符"
  safe_relative "$dir"
  case "$dir" in
    @sibling/*) no_links "$MAIN_PARENT" "${dir#*/}" ;;
    @home/*)
      [[ "${HOME:-}" = /* ]] || die "缺少绝对 HOME 路径"
      no_links "$HOME" "${dir#*/}" ;;
    @*) die "工作区根目录仅支持 @home 或 @sibling 前缀" ;;
    *) no_links "$MAIN_ROOT" "$dir" ;;
  esac
}
check_sync_file() {
  local lower
  safe_relative "$1"
  lower="$(printf '%s' "$1" | LC_ALL=C tr '[:upper:]' '[:lower:]')"
  case "/$lower/" in
    *secret*|*credential*|*token*|*/.ssh/*|*/.aws/*|*/.gnupg/*|*/.kube/*|*/.env/*|*/.env.*/*|*/id_*/*|\
    *.env/*|*.pem/*|*.key/*|*.p12/*|*.pfx/*|*.p8/*|*.jks/*|*.keystore/*|*.kdbx/*)
      die "敏感文件不允许自动同步，请单独配置" ;;
  esac
  no_links "$MAIN_ROOT" "$1"
}
[ ! -L "$MAIN_ROOT/.sdd" ] && [ ! -L "$CONF" ] || die "配置目录和文件不能是软链接"
if [ -e "$CONF" ]; then
  [ -f "$CONF" ] && [ -r "$CONF" ] || die "配置文件不可读"
  read_config
fi
case "$SDD_WORKTREE_SYNC_MODE" in copy|symlink) ;; *) die "无效的同步模式" ;; esac
check_worktree_dir "$SDD_WORKTREE_DIR"
valid_branch "$SDD_BRANCH_PREFIX"
[ -z "$SDD_BASE_BRANCH" ] || valid_branch "$SDD_BASE_BRANCH"
for protected in $SDD_PROTECTED_BRANCHES; do valid_branch "$protected"; done
for entry in $SDD_WORKTREE_SYNC; do
  check_sync_file "$entry"
done
if [ -z "$SDD_BASE_BRANCH" ]; then
  SDD_BASE_BRANCH="$(git -C "$MAIN_ROOT" symbolic-ref --quiet --short HEAD 2>/dev/null || echo master)"
fi
WT_ROOT="$(expand_wt_path "$SDD_WORKTREE_DIR")"

is_inside_main() { # <abs_path>
  local p="$1"
  [ "${p#"$MAIN_ROOT"/}" != "$p" ]
}

# 判定是否位于 SDD 自建目录之外（Antigravity / Orca / Codex / Pi / DeepSeek / Cursor 等外部宿主托管目录）
is_external_wt() { # <abs_path>
  local p="$1"
  [ "$p" != "$MAIN_ROOT" ] || return 1
  if [ -n "$WT_ROOT" ] && [ "${p#"$WT_ROOT"/}" != "$p" ]; then
    return 1
  fi
  return 0
}

is_protected() {
  local b="$1" p
  for p in $SDD_PROTECTED_BRANCHES "$SDD_BASE_BRANCH"; do
    [ "$b" = "$p" ] && return 0
  done
  return 1
}

# Git 默认忽略的本地文件也可能承载用户数据。无法读取清单时同样保留工作区。
has_local_files() {
  local entries
  entries="$(git -C "$1" ls-files --others --ignored --exclude-standard --directory)" || return 0
  [ -n "$entries" ]
}

is_legacy_managed_override() { # <override_value>
  case "$1" in
    antigravity-managed-worktree|managed-worktree) return 0 ;;
    *) return 1 ;;
  esac
}

meta_field() { # <meta.yaml> <key>
  [ -f "$1" ] || return 0
  sed -n "s/^$2:[[:space:]]*\"\{0,1\}\([^\"#]*\)\"\{0,1\}.*/\1/p" "$1" | head -1 | sed 's/[[:space:]]*$//'
}

# 精确匹配 workitems/{YYYYMMDD}-{slug} 或 workitems/FEAT-{YYYYMMDD}-{slug}，避免 auth 误匹配 user-auth
workitem_dir_for() {
  local slug="$1" root="${2:-$MAIN_ROOT}" d b
  [ -d "$root/workitems" ] || return 0
  for d in "$root/workitems"/*; do
    [ -d "$d" ] || continue
    b="$(basename "$d")"
    if [[ "$b" =~ ^(FEAT-)?[0-9]{8}-(.+)$ ]] && [ "${BASH_REMATCH[2]}" = "$slug" ]; then
      printf '%s\n' "$d"
      return 0
    fi
  done
}

# 按 meta.yaml 中 worktree（支持仓库相对路径、@sibling/@home/@external 编码或规范物理路径）反查 workitem 目录
workitem_by_rel() { # <path_or_encoded> [<root>]
  local target="$1" root="${2:-$MAIN_ROOT}" target_real="" target_enc="" m val exp exp_real
  [ -n "$target" ] || return 0
  [ -d "$root/workitems" ] || return 0
  if [ -d "$target" ]; then
    target_real="$(cd "$target" && pwd -P)"
    target_enc="$(encode_wt_path "$target_real")"
  else
    target_enc="$target"
  fi
  for m in "$root/workitems"/*/meta.yaml; do
    [ -f "$m" ] || continue
    val="$(meta_field "$m" worktree)"
    [ -n "$val" ] || continue
    if [ "$val" = "$target" ] || [ "$val" = "$target_enc" ]; then
      dirname "$m"
      return 0
    fi
    if [ -n "$target_real" ]; then
      exp="$(expand_wt_path "$val" || true)"
      if [ -n "$exp" ] && [ -d "$exp" ]; then
        exp_real="$(cd "$exp" && pwd -P)"
        if [ "$exp_real" = "$target_real" ]; then
          dirname "$m"
          return 0
        fi
      fi
    fi
  done
}

# 按 meta.yaml 中 feature_branch 反查 workitem 目录（解耦目录名与 slug）
workitem_by_branch() { # <branch> [<root>]
  local target="$1" root="${2:-$MAIN_ROOT}" m val
  [ -n "$target" ] && [ "$target" != "(detached)" ] || return 0
  [ -d "$root/workitems" ] || return 0
  for m in "$root/workitems"/*/meta.yaml; do
    [ -f "$m" ] || continue
    val="$(meta_field "$m" feature_branch)"
    if [ "$val" = "$target" ]; then
      dirname "$m"
      return 0
    fi
  done
}

# 在当前 worktree、主检出及所有已登记 worktree 中查找指定 slug 的 workitem 目录
find_workitem_any() { # <slug>
  local slug="$1" cr wi="" line wt_p
  cr="$(cur_root)"
  if [ -n "$cr" ]; then
    cr="$(cd "$cr" && pwd -P)"
    wi="$(workitem_dir_for "$slug" "$cr")"
    [ -n "$wi" ] && { printf '%s\n' "$wi"; return 0; }
  fi
  wi="$(workitem_dir_for "$slug" "$MAIN_ROOT")"
  [ -n "$wi" ] && { printf '%s\n' "$wi"; return 0; }
  while IFS= read -r line; do
    case "$line" in
      "worktree "*)
        wt_p="$(cd "${line#worktree }" 2>/dev/null && pwd -P || true)"
        [ -n "$wt_p" ] || continue
        wi="$(workitem_dir_for "$slug" "$wt_p")"
        if [ -n "$wi" ]; then
          printf '%s\n' "$wi"
          return 0
        fi
        ;;
    esac
  done <<EOF
$(git -C "$MAIN_ROOT" worktree list --porcelain 2>/dev/null)
EOF
}

# 计算从 dst 所在目录回到 MAIN_ROOT 的相对前缀（支持任意层级，不依赖 python）
rel_to_main_prefix() { # <wt_rel_dir> <file_rel_path>
  local combined="$1/$2" dir prefix=""
  dir="$(dirname "$combined")"
  while [ "$dir" != "." ] && [ "$dir" != "/" ] && [ -n "$dir" ]; do
    prefix="../$prefix"
    dir="$(dirname "$dir")"
  done
  printf '%s' "$prefix"
}

# 查找某分支当前签出在哪个 worktree（空表示未签出）
worktree_for_branch() {
  local target="$1"
  git -C "$MAIN_ROOT" worktree list --porcelain | awk -v tgt="refs/heads/$target" '
    /^worktree / { wt = substr($0, 10) }
    /^branch /   { if (substr($0, 8) == tgt) { print wt; exit } }
  '
}

# 四元组解耦：按 slug 解析真实 worktree 物理路径
# 以 Git 对应分支的登记目录为准，核对 meta.yaml.worktree。
resolve_worktree_path() { # <slug>
  local slug="$1" wi="" m_wt="" m_br="" exp="" p=""
  valid_slug "$slug"
  wi="$(find_workitem_any "$slug" || true)"
  if [ -n "$wi" ] && [ -f "$wi/meta.yaml" ]; then
    m_wt="$(meta_field "$wi/meta.yaml" worktree)"
    m_br="$(meta_field "$wi/meta.yaml" feature_branch)"
  fi
  m_br="${m_br:-$SDD_BRANCH_PREFIX/$slug}"
  valid_branch "$m_br"
  is_protected "$m_br" && die "不能对受保护分支执行此操作"
  p="$(worktree_for_branch "$m_br")"
  [ -n "$p" ] && [ -d "$p" ] || die "未找到登记的分支工作区"
  p="$(cd "$p" && pwd -P)"
  [ "$p" != "$MAIN_ROOT" ] || die "禁止操作主检出"
  [ "$(git -C "$p" symbolic-ref --quiet --short HEAD)" = "$m_br" ] || die "分支不一致"
  if [ -n "$m_wt" ] && [ "$m_wt" != "@managed" ]; then
    exp="$(expand_wt_path "$m_wt")"
    [ -d "$exp" ] && [ "$(cd "$exp" && pwd -P)" = "$p" ] || die "元数据路径与 Git 登记不一致"
  fi
  printf '%s\n' "$p"
}

# ---------- sync ----------
do_sync() {
  local wt="$1" f src dst wt_rel rel_prefix use_copy=0
  wt="$(cd "$wt" && pwd -P)"
  [ -n "$SDD_WORKTREE_SYNC" ] || { log "sync: 未声明 SDD_WORKTREE_SYNC，跳过"; return 0; }
  if [ "$SDD_WORKTREE_SYNC_MODE" = "copy" ] || ! is_inside_main "$wt"; then
    use_copy=1
  fi
  [ "$wt" != "$MAIN_ROOT" ] || die "不允许同步到主检出"
  local sync_branch registered
  sync_branch="$(git -C "$wt" symbolic-ref --quiet --short HEAD)" || die "同步需要已签出分支"
  registered="$(worktree_for_branch "$sync_branch")"
  [ -d "$registered" ] && [ "$(cd "$registered" && pwd -P)" = "$wt" ] || die "未登记工作区"
  wt_rel="${wt#"$MAIN_ROOT"/}"
  for f in $SDD_WORKTREE_SYNC; do
    no_links "$MAIN_ROOT" "$f"
    no_links "$wt" "$(dirname "$f")"
    src="$MAIN_ROOT/$f"; dst="$wt/$f"
    if [ ! -e "$src" ]; then log "sync: 主检出缺少 ${f}，跳过"; continue; fi
    if [ -e "$dst" ] || [ -L "$dst" ]; then log "sync: $f 已存在，跳过"; continue; fi
    [ -f "$src" ] || die "仅允许同步普通文件"
    git -C "$MAIN_ROOT" check-ignore -q -- "$f" && git -C "$wt" check-ignore -q -- "$f" ||
      die "同步文件须在两端均被 Git 忽略：$f"
    mkdir -p "$(dirname "$dst")"
    if [ "$use_copy" = 1 ]; then
      (umask 077; set -C; cat "$src" > "$dst")
      if ! is_inside_main "$wt" && [ "$SDD_WORKTREE_SYNC_MODE" != "copy" ]; then
        log "sync: copy (外部工作区自动副本) $f"
      else
        log "sync: copy    $f"
      fi
    else
      rel_prefix="$(rel_to_main_prefix "$wt_rel" "$f")"
      ln -s "${rel_prefix}${f}" "$dst"
      log "sync: symlink $f -> ${rel_prefix}${f}"
    fi
  done
}

# ---------- create ----------
cmd_create() {
  local slug="" base="" branch="" custom_dir="" ws_name="" do_sync_flag=1 base_explicit=0
  while [ $# -gt 0 ]; do
    case "$1" in
      --base)   base="$2"; base_explicit=1; shift 2 ;;
      --branch) branch="$2"; shift 2 ;;
      --dir)    [ -n "${2:-}" ] || die "--dir 需要指定目录"
                custom_dir="$2"; shift 2 ;;
      --name)   ws_name="$2"; shift 2 ;;
      --no-sync) do_sync_flag=0; shift ;;
      -*) die "未知选项 $1" ;;
      *) [ -z "$slug" ] && slug="$1" || die "多余参数 $1"; shift ;;
    esac
  done
  [ -n "$slug" ] || die "用法: create <slug> [--base <branch>] [--branch <name>] [--dir <root-dir>] [--name <workspace-name>] [--no-sync]"
  valid_slug "$slug"
  base="${base:-$SDD_BASE_BRANCH}"
  branch="${branch:-$SDD_BRANCH_PREFIX/$slug}"
  valid_branch "$base"; valid_branch "$branch"
  is_protected "$branch" && die "禁止使用受保护分支"
  [ "$base" != "$branch" ] || die "基线不能与功能分支相同"

  local wt_base path
  if [ -n "$custom_dir" ]; then
    check_worktree_dir "$custom_dir"
    wt_base="$(expand_wt_path "$custom_dir")"
  else
    wt_base="$WT_ROOT"
  fi
  [ -n "$wt_base" ] || die "无法解析目标 worktree 根目录"
  path="$wt_base/$slug"

  [ ! -L "$path" ] || die "目标是软链接"
  [ -e "$path" ] && die "目录已存在：$(encode_wt_path "$path")（若为残留请先 prune / remove）"
  git -C "$MAIN_ROOT" rev-parse --verify --quiet "$base^{commit}" >/dev/null || die "基线分支不存在：$base"

  # 仅当目标目录位于主检出仓库内部时，才要求命中 .gitignore
  if is_inside_main "$path"; then
    local rel_check="${path#"$MAIN_ROOT"/}"
    if ! git -C "$MAIN_ROOT" check-ignore -q -- "$rel_check" 2>/dev/null; then
      die "${rel_check} 位于仓库内部但未被 .gitignore 忽略，先加入 .gitignore 或改用仓库外 --dir 再创建"
    fi
  fi

  if [ -n "$(git -C "$MAIN_ROOT" status --porcelain)" ]; then
    log "WARN: 主检出有未提交改动；worktree 从 $base 干净签出，不包含这些改动"
  fi

  mkdir -p "$wt_base"
  if git -C "$MAIN_ROOT" show-ref --verify --quiet "refs/heads/$branch"; then
    log "分支 $branch 已存在，直接签出到 worktree"
    if [ "$base_explicit" = 1 ]; then
      log "WARN: 分支已存在，--base $base 仅作 meta.yaml 参考，未重建分支；请核对实际切开点"
    fi
    git -C "$MAIN_ROOT" worktree add "$path" "$branch" >/dev/null
  else
    git -C "$MAIN_ROOT" worktree add -b "$branch" "$path" "$base" >/dev/null
  fi
  [ "$do_sync_flag" = 1 ] && do_sync "$path"

  local enc wt_display_name
  enc="$(encode_wt_path "$path")"
  wt_display_name="${ws_name:-$slug}"
  log ""
  log "✓ worktree 就绪"
  hint "path   : $enc"
  hint "name   : $wt_display_name"
  hint "branch : $branch  (base: $base)"
  log ""
  log "写入 workitems/<YYYYMMDD>-$slug/meta.yaml："
  printf 'base_branch: "%s"\nfeature_branch: "%s"\nworktree_name: "%s"\nworktree: "%s"\nisolation_override: ""\n' \
    "$base" "$branch" "$wt_display_name" "$enc"
  log ""
  log "下一步：切换到该 worktree 并在其中开展所有 SDD 产物与代码改动。"
}

# ---------- adopt ----------
cmd_adopt() {
  local slug="" base="" branch="" ws_name="" do_sync_flag=1
  while [ $# -gt 0 ]; do
    case "$1" in
      --base)         base="$2"; shift 2 ;;
      --branch)       branch="$2"; shift 2 ;;
      --name)         ws_name="$2"; shift 2 ;;
      --no-sync)      do_sync_flag=0; shift ;;
      -*) die "未知选项 $1" ;;
      *) [ -z "$slug" ] && slug="$1" || die "多余参数 $1"; shift ;;
    esac
  done
  [ -n "$slug" ] || die "用法: adopt <slug> [--name <workspace-name>] [--base <branch>] [--branch <name>] [--no-sync]"
  valid_slug "$slug"

  local root cur_b
  root="$(cur_root)"; [ -n "$root" ] || die "不在 git 仓库内"
  root="$(cd "$root" && pwd -P)"
  [ "$root" != "$MAIN_ROOT" ] || die "adopt 必须在宿主（Antigravity / Orca / Codex / Pi / DeepSeek 等）已创建的独立 worktree 内执行，不能在主检出执行"

  base="${base:-$SDD_BASE_BRANCH}"
  branch="${branch:-$SDD_BRANCH_PREFIX/$slug}"
  valid_branch "$base"; valid_branch "$branch"
  is_protected "$branch" && die "禁止使用受保护分支"
  [ "$base" != "$branch" ] || die "基线不能与功能分支相同"
  git -C "$MAIN_ROOT" rev-parse --verify --quiet "$base^{commit}" >/dev/null || die "基线分支不存在：$base"

  # 对齐 feature 分支名
  cur_b="$(cur_branch)"
  if [ "$cur_b" != "$branch" ]; then
    local other_wt
    other_wt="$(worktree_for_branch "$branch" || true)"
    if [ -n "$other_wt" ]; then
      other_wt="$(cd "$other_wt" 2>/dev/null && pwd -P || printf '%s' "$other_wt")"
      if [ "$other_wt" != "$root" ]; then
        die "目标分支 ${branch} 已被另一工作区占用：$(encode_wt_path "$other_wt")，请在原工作区继续或另选分支"
      fi
    fi

    if git -C "$MAIN_ROOT" show-ref --verify --quiet "refs/heads/$branch"; then
      git -C "$root" checkout "$branch" >/dev/null
      log "✓ 已切换当前工作区至已有分支 ${branch}"
    elif [ "$cur_b" = "(detached)" ] || is_protected "$cur_b"; then
      git -C "$root" checkout -b "$branch" >/dev/null
      log "✓ 已基于当前 HEAD 创建并切换至分支 ${branch}"
    else
      git -C "$root" branch -m "$branch"
      log "✓ 已将宿主临时分支 ${cur_b} 重命名为 ${branch}"
    fi
  fi

  [ "$do_sync_flag" = 1 ] && do_sync "$root"

  local enc wt_display_name
  enc="$(encode_wt_path "$root")"
  wt_display_name="${ws_name:-$(basename "$root")}"
  log ""
  log "✓ 已纳管外部/宿主工作区"
  hint "path   : $enc"
  hint "name   : $wt_display_name"
  hint "branch : $branch  (base: $base)"
  log ""
  log "写入 workitems/<YYYYMMDD>-$slug/meta.yaml："
  printf 'base_branch: "%s"\nfeature_branch: "%s"\nworktree_name: "%s"\nworktree: "%s"\nisolation_override: ""\n' \
    "$base" "$branch" "$wt_display_name" "$enc"
}

# ---------- check ----------
cmd_check() {
  local slug="${1:-}" root branch fail=0 enc_root
  [ -z "$slug" ] || valid_slug "$slug"
  root="$(cur_root)"; [ -n "$root" ] || die "不在 git 仓库内"
  root="$(cd "$root" && pwd -P)"
  branch="$(cur_branch)"
  enc_root="$(encode_wt_path "$root")"
  printf 'cwd_root : %s\n' "$enc_root"
  printf 'branch   : %s\n' "$branch"

  local wi="" meta m_branch="" m_wt="" m_wt_name="" m_override="" m_phase="" m_status="" expect_path="" expect_real=""
  if [ -n "$slug" ]; then
    wi="$(workitem_dir_for "$slug" "$root")"
    [ -n "$wi" ] || wi="$(workitem_dir_for "$slug" "$MAIN_ROOT")"
  else
    wi="$(workitem_by_rel "$root" "$root")"
    [ -n "$wi" ] || wi="$(workitem_by_branch "$branch" "$root")"
    [ -n "$wi" ] || wi="$(workitem_by_rel "$root" "$MAIN_ROOT")"
    [ -n "$wi" ] || wi="$(workitem_by_branch "$branch" "$MAIN_ROOT")"
  fi
  [ -n "$wi" ] && m_override="$(meta_field "$wi/meta.yaml" isolation_override)"

  if [ "$root" = "$MAIN_ROOT" ]; then
    if [ "${SDD_ALLOW_MAIN:-0}" = 1 ]; then
      log "WARN: 位于主检出（SDD_ALLOW_MAIN=1 放行，仅限文档/流程类改动）"
    elif [ -n "$m_override" ] && ! is_legacy_managed_override "$m_override"; then
      log "WARN: 位于主检出（meta.yaml isolation_override 放行：${m_override}）"
    else
      if is_legacy_managed_override "$m_override"; then
        log "FAIL: 位于主检出目录（历史值 isolation_override=${m_override} 不得放行主检出，请切回独立 worktree 并更新 worktree 路径）"
      else
        log "FAIL: 位于主检出目录，SDD 实现/验证必须在独立 worktree 内进行"
        hint "CLI 创建：.sdd/scripts/sdd-worktree.sh create <slug>"
        hint "宿主托管：由 Antigravity / Orca / Codex 等创建 worktree 后在其中运行 .sdd/scripts/sdd-worktree.sh adopt <slug>"
      fi
      fail=1
    fi
  fi
  if is_protected "$branch"; then
    log "FAIL: 当前分支 $branch 为受保护/基线分支，不得直接实现"
    fail=1
  fi
  if [ "$branch" = "(detached)" ]; then
    log "FAIL: HEAD 处于 detached 状态"
    fail=1
  fi

  if [ -n "$wi" ]; then
    meta="$wi/meta.yaml"
    m_branch="$(meta_field "$meta" feature_branch)"
    m_wt="$(meta_field "$meta" worktree)"
    m_wt_name="$(meta_field "$meta" worktree_name)"
    m_phase="$(meta_field "$meta" phase)"
    m_status="$(meta_field "$meta" status)"
    if [ -n "$m_wt_name" ]; then
      printf 'wt_name  : %s\n' "$m_wt_name"
    fi
    if [ -n "$m_phase" ]; then
      printf 'workitem : %s [%s:%s]\n' "${wi#"$root"/}" "$m_phase" "${m_status:--}"
    else
      printf 'workitem : %s\n' "${wi#"$root"/}"
    fi

    if [ -n "$m_branch" ] && [ "$m_branch" != "$branch" ]; then
      log "FAIL: meta.yaml feature_branch=${m_branch}，当前分支=$branch"; fail=1
    fi

    if [ -n "$m_wt" ] && [ "$m_wt" != "@managed" ]; then
      expect_path="$(expand_wt_path "$m_wt" || true)"
      if [ -n "$expect_path" ] && [ -d "$expect_path" ]; then
        expect_real="$(cd "$expect_path" && pwd -P)"
        if [ "$expect_real" != "$root" ]; then
          if [ -z "$m_override" ] || is_legacy_managed_override "$m_override"; then
            log "FAIL: meta.yaml worktree=${m_wt}，当前目录为 ${enc_root}（请切换到绑定工作区或用 adopt 更新绑定）"
            fail=1
          fi
        fi
      else
        # 跨机器 / 云容器 / 重建工作区自适应降级：原路径在本机不存在时，只要处于非主检出且分支匹配则 WARN 放行
        if [ "$root" != "$MAIN_ROOT" ] && [ -n "$m_branch" ] && [ "$m_branch" = "$branch" ]; then
          log "WARN: meta.yaml 原登记路径 ${m_wt} 在本机不存在；当前为匹配分支 ${branch} 的独立 worktree，已按分支放行（可执行 adopt ${slug:-<slug>} 更新路径）"
        elif [ -z "$m_override" ] || is_legacy_managed_override "$m_override"; then
          log "FAIL: meta.yaml worktree=${m_wt} 在本机不存在且当前分支不匹配"; fail=1
        fi
      fi
    elif is_legacy_managed_override "$m_override"; then
      log "WARN: 检测到旧版 isolation_override=${m_override}，建议运行 adopt ${slug:-<slug>} 将 worktree 升级为 ${enc_root} 并清空 isolation_override"
    elif [ -z "$m_override" ]; then
      log "WARN: meta.yaml 缺少 worktree 路径字段（可运行 adopt ${slug:-<slug>} 补齐）"
    fi
  else
    log "WARN: 未找到与当前目录或分支绑定的 workitem meta.yaml（slug 未传或 meta.yaml 尚未建档）"
  fi

  if [ "$fail" = 0 ]; then log "OK: 工作区隔离检查通过"; else exit 1; fi
}

# ---------- status ----------
print_status_row() { # <path> <branch>
  local path="$1" branch="$2" dirty wi="" enc wname wi_label mp ms
  [ -n "$path" ] || return 0
  dirty="$(git -C "$path" status --porcelain 2>/dev/null | wc -l | tr -d ' ')"
  if [ "$path" = "$MAIN_ROOT" ]; then
    enc="."
    wname="(primary)"
    wi_label="(主检出：仅集成/切基线，不直接实现)"
  else
    enc="$(encode_wt_path "$path")"
    wi="$(workitem_by_rel "$path" "$path")"
    [ -n "$wi" ] || wi="$(workitem_by_branch "$branch" "$path")"
    [ -n "$wi" ] || wi="$(workitem_by_rel "$path" "$MAIN_ROOT")"
    [ -n "$wi" ] || wi="$(workitem_by_branch "$branch" "$MAIN_ROOT")"
    if [ -n "$wi" ]; then
      wname="$(meta_field "$wi/meta.yaml" worktree_name)"
      [ -n "$wname" ] || wname="$(basename "$path")"
      mp="$(meta_field "$wi/meta.yaml" phase)"
      ms="$(meta_field "$wi/meta.yaml" status)"
      if [ -n "$mp" ]; then
        wi_label="$(basename "$wi") [${mp}:${ms:--}]"
      else
        wi_label="$(basename "$wi")"
      fi
    else
      wname="$(basename "$path")"
      wi_label="-"
    fi
  fi
  printf '%-58s %-18s %-24s %5s  %s\n' "$enc" "$wname" "$branch" "$dirty" "$wi_label"
}

cmd_status() {
  local path="" branch="" line
  printf '%-58s %-18s %-24s %5s  %s\n' "WORKTREE" "NAME" "BRANCH" "DIRTY" "WORKITEM"
  while IFS= read -r line; do
    case "$line" in
      "worktree "*) path="$(cd "${line#worktree }" 2>/dev/null && pwd -P || printf '%s' "${line#worktree }")"; branch="" ;;
      "branch "*)   branch="${line#branch refs/heads/}" ;;
      "detached")   branch="(detached)" ;;
      "")
        print_status_row "$path" "$branch"
        path=""
        branch=""
        ;;
    esac
  done <<EOF
$(git -C "$MAIN_ROOT" worktree list --porcelain)
EOF
  [ -n "$path" ] && print_status_row "$path" "$branch"

  if [ -n "$WT_ROOT" ] && [ -d "$WT_ROOT" ]; then
    local d reg d_real
    reg="$(git -C "$MAIN_ROOT" worktree list --porcelain | awk '/^worktree /{print substr($0,10)}' | while IFS= read -r p; do (cd "$p" 2>/dev/null && pwd -P) || printf '%s\n' "$p"; done)"
    for d in "$WT_ROOT"/*/; do
      [ -d "$d" ] || continue
      d_real="$(cd "${d%/}" && pwd -P)"
      grep -qxF -- "$d_real" <<< "$reg" || printf '%-58s %-18s %-24s %5s  %s\n' "$(encode_wt_path "$d_real")" "$(basename "$d_real")" "(未登记，孤儿目录)" "-" "请核对登记和本地文件，保留待确认"
    done
  fi
}

# ---------- rebase ----------
cmd_rebase() {
  local slug="" onto=""
  while [ $# -gt 0 ]; do
    case "$1" in
      --onto) onto="$2"; shift 2 ;;
      -*) die "未知选项 $1" ;;
      *) [ -z "$slug" ] && slug="$1" || die "多余参数 $1"; shift ;;
    esac
  done
  [ -n "$slug" ] || die "用法: rebase <slug> [--onto <new-base>]"
  local path wi old_base enc
  path="$(resolve_worktree_path "$slug" || true)"
  [ -n "$path" ] && [ -d "$path" ] || die "未找到 ${slug} 对应的 worktree（请核对 meta.yaml 或执行 status 查看）"
  enc="$(encode_wt_path "$path")"
  [ -z "$(git -C "$path" status --porcelain)" ] || die "worktree（${enc}）有未提交改动，先 commit 再 rebase"

  wi="$(workitem_dir_for "$slug" "$path")"; [ -n "$wi" ] || wi="$(workitem_dir_for "$slug" "$MAIN_ROOT")"
  old_base="$(meta_field "${wi:+$wi/meta.yaml}" base_branch)"; old_base="${old_base:-$SDD_BASE_BRANCH}"

  valid_branch "$old_base"
  if [ -n "$onto" ]; then
    valid_branch "$onto"
    git -C "$MAIN_ROOT" rev-parse --verify --quiet "$onto^{commit}" >/dev/null || die "目标基线不存在：$onto"
    log "叠分支重挂：将 ${slug}（${enc}）从 $old_base 之后的提交重放到 $onto ..."
    if ! git -C "$path" rebase --onto "$onto" "$old_base"; then
      die "rebase 存在冲突，请在 ${enc} 内解决后执行 git rebase --continue（或 git rebase --abort）"
    fi
    log "✓ rebase --onto 完成；请将 meta.yaml 的 base_branch 更新为 \"$onto\" 并重跑验证"
  else
    git -C "$MAIN_ROOT" rev-parse --verify --quiet "$old_base^{commit}" >/dev/null || die "基线分支不存在：$old_base"
    log "将 ${slug}（${enc}）变基到 $old_base ..."
    if ! git -C "$path" rebase "$old_base"; then
      die "rebase 存在冲突，请在 ${enc} 内解决后执行 git rebase --continue（或 git rebase --abort）"
    fi
    log "✓ rebase 到 $old_base 完成；建议重跑关键测试确认无回归"
  fi
}

# ---------- merge ----------
cmd_merge() {
  local slug="" strategy="merge" do_rebase=0 keep_wt=0 rm_ext=0 message=""
  while [ $# -gt 0 ]; do
    case "$1" in
      --strategy) strategy="$2"; shift 2 ;;
      --rebase) do_rebase=1; shift ;;
      --keep-worktree) keep_wt=1; shift ;;
      --remove-external) rm_ext=1; shift ;;
      --message|-m) message="$2"; shift 2 ;;
      -*) die "未知选项 $1" ;;
      *) [ -z "$slug" ] && slug="$1" || die "多余参数 $1"; shift ;;
    esac
  done
  [ -n "$slug" ] || die "用法: merge <slug> [--strategy merge|ff|squash] [--rebase] [--keep-worktree] [--remove-external] [--message <msg>]"
  case "$strategy" in merge|ff|squash) ;; *) die "不支持的合并策略：${strategy}（可选 merge|ff|squash）" ;; esac

  local path branch wi base target_wt prev_branch="" enc
  path="$(resolve_worktree_path "$slug" || true)"
  [ -n "$path" ] && [ -d "$path" ] || die "未找到 ${slug} 对应的 worktree（请核对 meta.yaml 或执行 status 查看）"
  enc="$(encode_wt_path "$path")"
  [ -z "$(git -C "$path" status --porcelain)" ] || die "feature worktree（${enc}）有未提交改动，先提交再合并"

  branch="$(git -C "$path" symbolic-ref --quiet --short HEAD 2>/dev/null || true)"
  [ -n "$branch" ] || die "feature worktree 处于 detached HEAD，无法合并"
  wi="$(workitem_dir_for "$slug" "$path")"; [ -n "$wi" ] || wi="$(workitem_dir_for "$slug" "$MAIN_ROOT")"
  base="$(meta_field "${wi:+$wi/meta.yaml}" base_branch)"; base="${base:-$SDD_BASE_BRANCH}"
  valid_branch "$base"
  [ "$base" != "$branch" ] || die "基线不能与功能分支相同"
  git -C "$MAIN_ROOT" rev-parse --verify --quiet "$base^{commit}" >/dev/null || die "目标基线分支不存在：$base"

  if [ "$do_rebase" = 1 ]; then
    log "合前变基：$branch -> $base ..."
    git -C "$path" rebase "$base" || die "rebase 冲突，请在 ${enc} 解决并重测后再执行 merge"
  fi

  # 定位承载目标分支 base 的检出目录（优先复用已签出 base 的 worktree，否则用干净主检出）
  target_wt="$(worktree_for_branch "$base" || true)"
  if [ -z "$target_wt" ]; then
    [ -z "$(git -C "$MAIN_ROOT" status --porcelain)" ] || die "主检出有未提交改动，无法切到 $base 执行合并"
    prev_branch="$(git -C "$MAIN_ROOT" symbolic-ref --quiet --short HEAD 2>/dev/null || true)"
    git -C "$MAIN_ROOT" checkout "$base" >/dev/null
    target_wt="$MAIN_ROOT"
  else
    [ -z "$(git -C "$target_wt" status --porcelain)" ] || die "目标分支 ${base} 所在工作区（$(encode_wt_path "$target_wt")）有未提交改动，先清理再合并"
  fi

  local merge_msg="${message:-merge(sdd): 合并 ${branch} 到 ${base}}"
  log "正在以 ${strategy} 策略将 ${branch} 合入 ${base} ..."
  case "$strategy" in
    ff)
      git -C "$target_wt" merge --ff-only "$branch" || die "无法 fast-forward，请先执行 rebase $slug 再 merge"
      ;;
    merge)
      git -C "$target_wt" merge --no-ff "$branch" -m "$merge_msg" || die "合并冲突，请在 $(encode_wt_path "$target_wt") 解决冲突后完成提交，再用 remove $slug --delete-branch 清理"
      ;;
    squash)
      git -C "$target_wt" merge --squash "$branch" || die "squash 合并冲突，请在 $(encode_wt_path "$target_wt") 解决后提交，再用 remove $slug --delete-branch --merged 清理"
      if [ -z "$(git -C "$target_wt" diff --cached --name-only)" ]; then
        log "WARN: $branch 相对 $base 无净增量变更，跳过 squash commit"
      else
        git -C "$target_wt" commit -m "$merge_msg" >/dev/null
      fi
      ;;
  esac

  local merged_sha
  merged_sha="$(git -C "$target_wt" rev-parse --short HEAD)"
  log "✓ 已合入 ${base} @ ${merged_sha}（strategy=${strategy}）"

  if [ -n "$prev_branch" ] && [ "$prev_branch" != "$base" ]; then
    git -C "$MAIN_ROOT" checkout "$prev_branch" >/dev/null || true
  fi

  if [ "$keep_wt" = 1 ]; then
    log "保留 worktree（--keep-worktree）；后续请执行 remove $slug --delete-branch --merged 清理"
  elif has_local_files "$path"; then
    log "工作区存在被 Git 忽略的本地文件，已保留工作区和分支，请先核对。"
  elif is_external_wt "$path" && [ "$rm_ext" = 0 ]; then
    log "保留外部宿主托管工作区（${enc}），避免破坏 Antigravity / Orca / Codex / Pi 等活动会话句柄。"
    hint "建议在对应宿主中归档/删除该工作区，或在切回主检出后执行：.sdd/scripts/sdd-worktree.sh remove $slug --remove-external --delete-branch --merged"
  else
    git -C "$MAIN_ROOT" worktree remove "$path"
    git -C "$MAIN_ROOT" branch -D "$branch" >/dev/null
    log "✓ 已清理 worktree（${enc}）并删除分支 ${branch}"
  fi
}

# ---------- remove ----------
cmd_remove() {
  local slug="" force=0 delbr=0 merged_override=0 rm_ext=0
  while [ $# -gt 0 ]; do
    case "$1" in
      --force) force=1; shift ;;
      --delete-branch) delbr=1; shift ;;
      --merged) merged_override=1; shift ;;
      --remove-external) rm_ext=1; shift ;;
      -*) die "未知选项 $1" ;;
      *) [ -z "$slug" ] && slug="$1" || die "多余参数 $1"; shift ;;
    esac
  done
  [ -n "$slug" ] || die "用法: remove <slug> [--force] [--delete-branch] [--merged] [--remove-external]"
  local path branch base wi enc
  path="$(resolve_worktree_path "$slug" || true)"
  [ -n "$path" ] && [ -d "$path" ] || die "未找到 ${slug} 对应的 worktree（请核对 meta.yaml 或执行 status 查看）"
  enc="$(encode_wt_path "$path")"
  if is_external_wt "$path" && [ "$rm_ext" = 0 ]; then
    die "${enc} 为外部 Agent 托管工作区，建议在对应宿主（Antigravity / Orca / Codex 等）中移除，或显式加 --remove-external"
  fi
  branch="$(git -C "$path" symbolic-ref --quiet --short HEAD 2>/dev/null || true)"
  wi="$(workitem_dir_for "$slug" "$path")"; [ -n "$wi" ] || wi="$(workitem_dir_for "$slug" "$MAIN_ROOT")"
  base="$(meta_field "${wi:+$wi/meta.yaml}" base_branch)"; base="${base:-$SDD_BASE_BRANCH}"
  valid_branch "$base"
  [ "$base" != "$branch" ] || die "基线不能与功能分支相同"
  if [ "$force" = 0 ] && [ -n "$(git -C "$path" status --porcelain)" ]; then
    die "worktree（${enc}）有未提交改动，先提交或加 --force"
  fi
  if [ "$force" = 0 ] && has_local_files "$path"; then
    die "工作区含 Git 忽略文件，请先核对并备份"
  fi
  if [ "$force" = 1 ]; then git -C "$MAIN_ROOT" worktree remove --force "$path"; else git -C "$MAIN_ROOT" worktree remove "$path"; fi
  log "✓ 已移除 worktree ${enc}"
  if [ "$delbr" = 1 ] && [ -n "$branch" ]; then
    if [ "$merged_override" = 1 ]; then
      git -C "$MAIN_ROOT" branch -D "$branch" >/dev/null
      log "✓ 已删除分支 ${branch}（--merged 确认已通过 PR/squash 合入 ${base}）"
    elif git -C "$MAIN_ROOT" merge-base --is-ancestor "$branch" "$base" 2>/dev/null; then
      git -C "$MAIN_ROOT" branch -D "$branch" >/dev/null
      log "✓ 已删除分支 ${branch}（已合入 ${base}）"
    else
      log "WARN: 分支 $branch 未在本地提交树中合入 ${base}（若已在远程 Squash Merge，请用 git branch -D $branch 或下次加 --merged）"
    fi
  fi
}

# ---------- prune ----------
cmd_prune() {
  git -C "$MAIN_ROOT" worktree prune -v
  cmd_status | grep '孤儿目录' || log "无孤儿目录"
}

# ---------- main ----------
cmd="${1:-help}"; shift || true
case "$cmd" in
  base)
    if is_inside_main "$WT_ROOT"; then
      git -C "$MAIN_ROOT" check-ignore -q -- "${WT_ROOT#"$MAIN_ROOT"/}/sdd-probe" ||
        die "Worktree directory must be ignored. 请在 .gitignore 中忽略 $SDD_WORKTREE_DIR/"
    fi
    printf '%s\n' "$SDD_BASE_BRANCH" ;;
  create) cmd_create "$@" ;;
  adopt)  cmd_adopt "$@" ;;
  check)  cmd_check "$@" ;;
  status) cmd_status ;;
  sync)
    if [ -n "${1:-}" ]; then
      sync_target="$(resolve_worktree_path "$1" || true)"
      [ -n "$sync_target" ] && [ -d "$sync_target" ] || die "未找到 $1 对应的 worktree"
      do_sync "$sync_target"
    else
      do_sync "$(cur_root)"
    fi ;;
  rebase) cmd_rebase "$@" ;;
  merge)  cmd_merge "$@" ;;
  remove) cmd_remove "$@" ;;
  prune)  cmd_prune ;;
  help|-h|--help) sed -n '2,30p' "$SELF/sdd-worktree.sh" | sed 's/^# \{0,1\}//' ;;
  *) die "未知命令 ${cmd}（base|create|adopt|check|status|sync|rebase|merge|remove|prune）" ;;
esac
