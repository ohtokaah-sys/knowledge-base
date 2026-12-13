#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pack_deliverable.py · 交付包唯一入口（Python 等价版，跨平台）

用法：
    python3 tools/pack_deliverable.py <目录> [--name 名称] [--dry-run]

与同目录 shell 版顺序完全一致，任一步失败即不出包：
  1. 生成 MANIFEST（唯一生成源，字数含自身）
  2. 生成表比对（目录/检查项/编号族三张表必须先等于源渲染结果）+ 文档自洽检查，rc 必须 0
  3. 打包（tar.gz，排除 __pycache__ / *.pyc / *.orig / *.bak）
  4. 解包到临时目录 + 逐文件哈希比对（调 --verify）
  5. 打印包路径、大小、sha256

退出码：0 成功；1 闸拒绝；2 用法或输入错误。
纪律：不删除任何文件；同名包自动加时间戳后缀，不覆盖。
只用标准库，Windows 无需 bash 即可校验与出包。
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
import shutil

EXCLUDES_DIR = {"__pycache__"}
EXCLUDES_SUFFIX = (".pyc", ".orig", ".bak")


def die(msg: str, rc: int = 1) -> "NoReturn":  # noqa: F821
    print(msg, file=sys.stderr)
    sys.exit(rc)


def usage(rc: int = 2) -> "NoReturn":  # noqa: F821
    print("用法: python3 tools/pack_deliverable.py <目录> [--name 名称] [--dry-run]", file=sys.stderr)
    sys.exit(rc)


def pack_version(root: str) -> str:
    """包名里的版本号：从已知缺陷章的版本行取，取不到就不加。"""
    p = os.path.join(root, "10-已知缺陷.md")
    try:
        with open(p, encoding="utf-8") as f:
            for line in f:
                m = re.search(r"版本：\s*(v\d+\.\d+)", line)
                if m:
                    return m.group(1)
    except OSError:
        pass
    return ""


def skip_path(rel: str) -> bool:
    parts = rel.replace("\\", "/").split("/")
    if any(part in EXCLUDES_DIR for part in parts):
        return True
    return rel.endswith(EXCLUDES_SUFFIX)


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:]]
    if not args or args[0] in ("-h", "--help"):
        if args and args[0] in ("-h", "--help"):
            print(__doc__)
            return 0
        usage()
    root = args.pop(0)
    name = ""
    dry = False
    while args:
        a = args.pop(0)
        if a == "--name":
            if not args:
                usage()
            name = args.pop(0)
        elif a == "--dry-run":
            dry = True
        else:
            print(f"未知参数: {a}", file=sys.stderr)
            return 2

    if not os.path.isdir(root):
        usage()
    root = os.path.abspath(root)
    base = os.path.basename(root)
    parent = os.path.dirname(root)
    ts = time.strftime("%Y%m%d-%H%M%S")
    py = sys.executable

    chk = os.path.join(root, "tools", "doc_consistency_check.py")
    if not os.path.isfile(chk):
        die("GATE FAIL: 找不到 tools/doc_consistency_check.py（本包不自足）")

    # 解包比对依赖「路径可无损往返」：文件名或父目录含反斜杠时先机械拒绝。
    bad = []
    for d, _sub, files in os.walk(root):
        for n in files:
            rel = os.path.relpath(os.path.join(d, n), root).replace(os.sep, "/")
            if chr(92) in rel:
                bad.append(rel)
    if chr(92) in root:
        bad.append(root)
    if bad:
        die("GATE FAIL: 路径含反斜杠（解包比对无法无损往返）：" + " ".join(bad[:5]))

    print("== 1/5 生成 MANIFEST（唯一生成源）==")
    if subprocess.call([py, chk, "--emit-manifest", root]) != 0:
        die("GATE FAIL: MANIFEST 生成失败")

    print("== 2/5 生成表比对 + 自洽检查（rc 必须 0）==")
    gen = os.path.join(root, "tools", "gen_tables.py")
    if not os.path.isfile(gen):
        die("GATE FAIL: 找不到 tools/gen_tables.py（三张表无法重算，本包不自足）")
    if subprocess.call([py, gen, root, "--check"]) != 0:
        die("GATE FAIL: 三张生成表与源不一致（被手改，或改源后没重跑 gen_tables.py）")
    rc = subprocess.call([py, chk, root])
    if rc != 0:
        die(f"GATE FAIL: 自洽检查未过（rc={rc}），拒绝出包")

    if dry:
        print("DRY-RUN：检查已过，未打包")
        return 0

    ver = pack_version(root)
    stem = name or (f"{base}-{ver}" if ver else f"{base}-final")
    out = os.path.join(parent, f"{stem}-{ts}.tar.gz")
    if os.path.exists(out):
        out = out[: -len(".tar.gz")] + "-b.tar.gz"

    print("== 3/5 打包 ==")
    def _filter(tf: tarfile.TarInfo):
        rel = tf.name[len(base) + 1:] if tf.name.startswith(base + "/") else tf.name
        if rel and skip_path(rel):
            return None
        return tf

    try:
        with tarfile.open(out, "w:gz") as tf:
            tf.add(root, arcname=base, filter=_filter)
    except OSError as e:
        die(f"GATE FAIL: 打包失败（{e}）")

    print("== 4/5 解包比对 ==")
    tmp = tempfile.mkdtemp(prefix=f"packchk-{ts}-", dir=os.environ.get("TMPDIR") or None)
    try:
        with tarfile.open(out, "r:gz") as tf:
            tf.extractall(tmp)
        rc = subprocess.call([py, chk, "--verify", root,os.path.join(tmp, base)])
        if rc != 0:
            die("GATE FAIL: 解包后哈希不一致（包内容与源目录不符）")
    except (tarfile.TarError, OSError) as e:
        die(f"GATE FAIL: 解包失败（{e}）")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("== 5/5 摘要 ==")
    size = os.path.getsize(out)
    h = hashlib.sha256()
    with open(out, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    try:
        with open(os.path.join(root, "MANIFEST.md"), encoding="utf-8") as f:
            for line in f:
                if line.startswith("文件数："):
                    print(line.rstrip())
                    break
    except OSError:
        pass
    print(f"包: {out}")
    print(f"大小: {size} 字节   sha256: {h.hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
