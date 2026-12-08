#!/usr/bin/env bash
# pack_deliverable.sh · 交付包唯一入口（随包分发版，跨平台）
#
# 用法：  pack_deliverable.sh <目录> [--name 名称] [--dry-run]
#
# 顺序固定，任一步失败 ⇒ 不出包：
#   1. 生成 MANIFEST（唯一生成源，字数含自身）
#   2. 生成表比对（目录/检查项/编号族三张表必须先等于源渲染结果）+ 文档自洽检查，rc 必须 0
#   3. 打包
#   4. 解包到新目录 + 逐文件哈希比对（调 --verify，纯 Python，不依赖 find/wc/sha256sum）
#   5. 打印包路径、大小、sha256
#
# 退出码：0 成功；1 闸拒绝；2 用法/输入错误
# 纪律：不删除任何文件；同名包自动加时间戳后缀，不覆盖。
# 依赖：bash、python3、tar。Windows 下用 Git Bash 或 WSL 跑。

set -uo pipefail

DIR="${1:-}"
shift || true
NAME=""; DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --name) NAME="${2:-}"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) echo "未知参数: $1" >&2; exit 2 ;;
  esac
done

if [ -z "$DIR" ] || [ ! -d "$DIR" ]; then
  echo "用法: pack_deliverable.sh <目录> [--name 名称] [--dry-run]" >&2
  exit 2
fi
DIR="$(cd "$DIR" && pwd)"
BASE="$(basename "$DIR")"
PARENT="$(dirname "$DIR")"
TS="$(date +%Y%m%d-%H%M%S)"

CHK="$DIR/tools/doc_consistency_check.py"
if [ ! -f "$CHK" ]; then
  echo "GATE FAIL: 找不到 tools/doc_consistency_check.py（本包不自足）" >&2
  exit 1
fi

# 解包比对依赖「路径可无损往返」：文件名或父目录含反斜杠时，Windows 侧 tar/比对表
# 会把同一个文件写成两种样子，导致哈希比对假失败。这里先机械拒绝。
BADP=$(python3 - "$DIR" <<'PYX'
import os, sys
root = sys.argv[1]
bad = [os.path.relpath(os.path.join(d, n), root).replace(os.sep, '/')
       for d, _s, fs in os.walk(root) for n in fs if chr(92) in n]
bad += [p for p in (root,) if chr(92) in p]
print('\n'.join(bad[:5]))
PYX
)
if [ -n "$BADP" ]; then
  echo "GATE FAIL: 路径含反斜杠（解包比对无法无损往返）：$BADP" >&2
  exit 1
fi

echo "== 1/5 生成 MANIFEST（唯一生成源）=="
python3 "$CHK" --emit-manifest "$DIR" || { echo "GATE FAIL: MANIFEST 生成失败" >&2; exit 1; }

echo "== 2/5 生成表比对 + 自洽检查（rc 必须 0）=="
GEN="$DIR/tools/gen_tables.py"
if [ ! -f "$GEN" ]; then
  echo "GATE FAIL: 找不到 tools/gen_tables.py（目录/检查项/编号族表无法重算，本包不自足）" >&2
  exit 1
fi
if ! python3 "$GEN" "$DIR" --check; then
  echo "GATE FAIL: 三张生成表与源不一致（被手改，或改源后没重跑 gen_tables.py）" >&2
  exit 1
fi
python3 "$CHK" "$DIR"
RC=$?
if [ $RC -ne 0 ]; then
  echo "GATE FAIL: 自洽检查未过（rc=$RC），拒绝出包" >&2
  exit 1
fi

if [ "$DRY" -eq 1 ]; then
  echo "DRY-RUN：检查已过，未打包"
  exit 0
fi

OUT="${PARENT}/${NAME:-${BASE}-final}-${TS}.tar.gz"
[ -e "$OUT" ] && OUT="${OUT%.tar.gz}-b.tar.gz"

echo "== 3/5 打包 =="
tar -czf "$OUT" --exclude="__pycache__" --exclude="*.pyc" --exclude="*.orig" --exclude="*.bak" -C "$PARENT" "$BASE" || { echo "GATE FAIL: 打包失败" >&2; exit 1; }

echo "== 4/5 解包比对 =="
TMP="${TMPDIR:-/tmp}/packchk-${TS}"
mkdir -p "$TMP"
tar -xzf "$OUT" -C "$TMP" || { echo "GATE FAIL: 解包失败（包损坏）" >&2; exit 1; }
python3 "$CHK" --verify "$DIR" "$TMP/$BASE"
if [ $? -ne 0 ]; then
  echo "GATE FAIL: 解包后哈希不一致（包内容与源目录不符）" >&2
  exit 1
fi

echo "== 5/5 摘要 =="
SIZE=$(python3 -c "import os,sys;print(os.path.getsize(sys.argv[1]))" "$OUT")
SHA=$(python3 -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" "$OUT")
grep -m1 '文件数：' "$DIR/MANIFEST.md" || true
echo "包: $OUT"
echo "大小: $SIZE 字节   sha256: $SHA"
