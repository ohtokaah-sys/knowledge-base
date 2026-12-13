#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_tables.py — 目录表 / 检查项表 / 编号族表 的生成器（唯一实现）

为什么要有这个文件：
  这三张表原先手写。代码加到 CK20 时，13 章表还停在 CK16；09 章 D 族实际到 D8，
  表里写 D1–D9。这类漂移对读者是静默的——没人会拿代码去对表。
  现在表由本脚本从源渲染，checker 的 CK21（重算比对：表被手改/未重生成即红）
  与 CK22（区间展开 vs 正文实测成员：区间里藏空洞即红）双向夹住。

源（改源，不改表）：
  tools/registry.yaml      — 行 / 序 / 区间：章节号+标题（且与各文 H1 对账）、各编号族的区间
  tools/toc_meta.json      — 目录表每行的「内容 / 一句话判据」
  tools/check_registry.py  — 检查项清单 CHECKS（含义 / 级别）
  tools/family_registry.json   — 编号族的「含义 / 定义处」+ 成员核对源

散文与机械分开：registry.yaml 只回答「有哪些行、按什么顺序、区间是什么」；
  「一句话判据 / 含义」这类散文在另外三个源里，不往 registry 里堆，避免变成大字典。
  两边对账（不符即 rc=3）：chapters 与 toc_meta 行集合双向相等、ranges 与 family_registry
  族集合双向相等、有成员族的区间必须等于定义处实测、非 "--" 章节的号与标题必须对上 H1。

用法：
  python3 tools/gen_tables.py <pkg_root> --check    # 只比对不落盘：不一致 rc≠0（打包门 / CI 用）
  python3 tools/gen_tables.py <pkg_root> --emit     # 重写三块
  两个参数必须二选一：不给参数或同时给两个 → rc=2（不猜你要哪个方向）

退出码：0 一致或已写入 ｜ 1 --check 发现漂移 ｜ 2 用法错误 ｜ 3 源不足拒绝生成（零写入）

失败即闭嘴不写（rc=3）：某个族在定义处找不到定义行、或包里出现未登记的文档，
  生成器**不猜、不补、不输出空表**——宁可红，不可给出一张看起来正常的假表。
"""

import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------- 块定义

BLOCKS = [
    # (文档, 块名, 渲染函数名)
    ("README.md", "toc", "render_toc"),
    ("13-术语表.md", "checks", "render_checks"),
    ("13-术语表.md", "families", "render_families"),
]

BEGIN = "<!-- gen:{name}:begin · 由 tools/gen_tables.py 从源渲染，勿手改 -->"
END = "<!-- gen:{name}:end -->"

SELF = "README.md"          # 目录表所在的文档本身不列进目录
IGNORE_TOP = {"__pycache__", "maintenance", ".github", "en"}
# 顶层元文件：GitHub 约定位置的社区文件，不进「阅读主线」目录表（仍在 MANIFEST 里登记）
IGNORE_FILES = {"LICENSE", "CITATION.cff", "CONTRIBUTING.md", "SECURITY.md",
                "CODE_OF_CONDUCT.md", ".gitignore"}

ID_ROW_RE = r"^\|\s*\**`?{fam}(\d{{1,2}})\b"


class GenError(Exception):
    """源数据不足以生成一张真表：拒绝输出。"""


# ---------------------------------------------------------------- 取源

def _load_json(root: Path, rel: str):
    p = root / rel
    if not p.is_file():
        raise GenError(f"源文件缺失：{rel}")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise GenError(f"源文件不是合法 JSON：{rel}（{e}）")


def _load_registry(root: Path):
    p = root / "tools" / "check_registry.py"
    if not p.is_file():
        raise GenError("源文件缺失：tools/check_registry.py")
    spec_key = "CHECKS"
    ns = {}
    src = p.read_text(encoding="utf-8")
    # 只执行字面量赋值，不 import（避免副作用），用 ast 取常量
    import ast
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == spec_key for t in node.targets):
            ns[spec_key] = ast.literal_eval(node.value)
    if spec_key not in ns:
        raise GenError("tools/check_registry.py 里找不到 CHECKS 清单")
    return ns[spec_key]


def _load_registry_yaml(root: Path):
    """读 tools/registry.yaml：只取「行 / 序 / 区间」两类数据。

    返回 {"chapters": [(章节号, 标题, 路径)],
          "ranges": [(族键, 区间文本, 定义处文件, 成员正则, 作用域)]}。
    格式约束：段落头 chapters:/ranges:，条目以 "- " 开头、竖线分隔；行序即表里的行序。
    ranges 每行 5 段：族键|区间|定义处文件|成员正则|作用域；成员正则为 -- 表示散文族。
    """
    p = root / "tools" / "registry.yaml"
    if not p.is_file():
        raise GenError("源文件缺失：tools/registry.yaml（行/序/区间没有单一源）")
    out = {"chapters": [], "ranges": []}
    section = None
    text = p.read_text(encoding="utf-8")
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line in ("chapters:", "ranges:"):
            section = line[:-1]
            continue
        if section and line.startswith("- "):
            parts = [x.strip() for x in line[2:].split("|")]
            if section == "chapters":
                if len(parts) != 3:
                    raise GenError(f"tools/registry.yaml 第 {lineno} 行：章节行应为 3 段（号|标题|路径）")
                out["chapters"].append(tuple(parts))
            else:
                if len(parts) != 5:
                    raise GenError(f"tools/registry.yaml 第 {lineno} 行：区间行应为 5 段"
                                   f"（族|区间|定义处文件|成员正则|作用域）")
                out["ranges"].append(tuple(parts))
            continue
        raise GenError(f"tools/registry.yaml 第 {lineno} 行无法解析：{line[:40]}")
    if not out["chapters"] or not out["ranges"]:
        raise GenError("registry.yaml 里 chapters / ranges 至少要各有一行")
    seen = set()
    for no, title, rel in out["chapters"]:
        if rel in seen:
            raise GenError(f"registry.yaml 里重复登记同一路径：{rel}")
        seen.add(rel)
    gseen = set()
    for key, *_rest in out["ranges"]:
        if key in gseen:
            raise GenError(f"registry.yaml 里重复登记同一族：{key}")
        gseen.add(key)
    return out


# ---------------------------------------------------------------- 成员实测

def _measure(root: Path, rel: str, pat: str):
    """在定义处文件里按成员正则实测，返回 {前缀: {编号…}}。

    这是本轮补上的关键一步：区间不再只靠 registry 手填，而是与正文实测比对。
    """
    p = root / rel
    if not p.is_file():
        raise GenError(f"定义处文件不存在：{rel}")
    rx = re.compile(r"(?<![A-Za-z0-9])(" + pat + r")(?!\d)")
    got = {}
    for m in rx.finditer(p.read_text(encoding="utf-8")):
        mm = re.match(r"([A-Z]{1,2})(\d+)$", m.group(1))
        if mm:
            got.setdefault(mm.group(1), set()).add(int(mm.group(2)))
    if not got:
        raise GenError(f"{rel} 里没有任何符合「{pat}」的成员（区间会成空话，拒绝生成）")
    return got


def _expand(text: str):
    """把「S1–S5」「D1–D8、I1–I11」这类区间文本展开成 {前缀: {编号…}}。"""
    got = {}
    for seg in text.split("、"):
        seg = seg.strip()
        m = re.fullmatch(r"([A-Z]{1,2})(\d+)\s*[–—~-]\s*([A-Z]{1,2})?(\d+)", seg)
        if m:
            pre, a = m.group(1), int(m.group(2))
            pre2, b = m.group(3) or pre, int(m.group(4))
            if pre2 != pre:
                # A1–F6 形态：字母区间 × 数字区间（证据二维坐标这类）
                for code in range(ord(pre), ord(pre2) + 1):
                    got.setdefault(chr(code), set()).update(range(a, b + 1))
                continue
            got.setdefault(pre, set()).update(range(a, b + 1))
            continue
        m = re.fullmatch(r"([A-Z]{1,2})(\d+)", seg)
        if m:
            got.setdefault(m.group(1), set()).add(int(m.group(2)))
    return got


def _compress(fam: str, ids):
    ids = sorted(ids)
    segs, start, prev = [], ids[0], ids[0]
    for cur in ids[1:] + [None]:
        if cur is None or cur != prev + 1:
            segs.append(f"{fam}{start}–{fam}{prev}" if start != prev else f"{fam}{start}")
            if cur is None:
                break
            start = cur
        prev = cur
    return "、".join(segs)


# ---------------------------------------------------------------- 渲染

def _table(header, rows):
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def _toc_paths(root: Path, meta):
    """校验：包内每个文件要么自己登记，要么落在某个登记过的目录行下。"""
    registered = [r["path"].rstrip("/") for r in meta["rows"]]
    dirs = [p + "/" for p in registered if (root / p).is_dir()]
    files = []
    for p in sorted(root.rglob("*")):
        rel_parts = p.relative_to(root).parts
        if not p.is_file() or any(x in IGNORE_TOP for x in rel_parts):
            continue
        rel = "/".join(rel_parts)
        if rel == SELF:
            continue
        if len(rel_parts) == 1 and rel in IGNORE_FILES:
            continue
        files.append(rel)
    missing = [f for f in files
               if f not in registered and f != "MANIFEST.md"
               and not any(f.startswith(d) for d in dirs)]
    ghost = [p for p in registered if not (root / p).exists()]
    if missing:
        raise GenError("包内这些文件没有在 tools/toc_meta.json 登记（目录会漏项）："
                       + "、".join(missing))
    if ghost:
        raise GenError("tools/toc_meta.json 登记了不存在的路径（目录会指空）："
                       + "、".join(ghost))
    return files


def _h1(root: Path, rel: str) -> str:
    """读文档第一个 `# ` 行（H1），用于核对 registry 的章节号/标题。"""
    p = root / rel
    if not p.is_file():
        raise GenError(f"{rel} 不存在，无法核对 H1")
    return next((ln for ln in p.read_text(encoding="utf-8").splitlines()
                 if ln.startswith("# ")), "")


def render_toc(root: Path) -> str:
    meta = _load_json(root, "tools/toc_meta.json")
    reg = _load_registry_yaml(root)
    _toc_paths(root, meta)          # 覆盖校验：包内文件一个都不能漏、登记的路径不能指空
    prose = {r["path"]: r for r in meta["rows"]}
    order = [rel for _, _, rel in reg["chapters"]]
    miss = [p for p in order if p not in prose]
    extra = [p for p in prose if p not in order]
    if miss:
        raise GenError("tools/registry.yaml 登记了 toc_meta.json 没有散文口径的行（表会缺内容）："
                       + "、".join(miss))
    if extra:
        raise GenError("tools/toc_meta.json 里有 registry.yaml 未排的行（表里会出现无主行）："
                       + "、".join(extra))
    rows = []
    for no, title, rel in reg["chapters"]:
        if no != "--":
            head = _h1(root, rel)
            if not head.startswith(f"# {no} · {title}"):
                raise GenError(f"章节号/标题与正文 H1 不符：registry 写「{no} · {title}」，"
                               f"{rel} 的 H1 是「{head[:40]}」")
        spec = prose[rel]
        what = spec["what"]
        if "glob" in spec:
            n = len(list((root / rel).glob(spec["glob"])))
            what = what.replace("{n}", str(n))
        rows.append([f"`{rel}`", what, spec["crit"]])
    rows.append(["`MANIFEST.md`", "包内全部文件、哈希与统计（生成物，勿手改）",
                 "对不上就是包坏了"])
    return _table(["文件", "内容", "一句话判据"], rows)


def render_checks(root: Path) -> str:
    checks = _load_registry(root)
    reg = _load_registry_yaml(root)
    got = _compress("CK", [int(c[0][2:]) for c in checks])
    want = next((r[1] for r in reg["ranges"] if r[0] == "CK"), None)
    if want != got:
        raise GenError(f"CK 区间口径不一致：registry.yaml 写「{want}」，"
                       f"check_registry.py 实测「{got}」（加了检查项就同步 registry）")
    rows = [[c, d, lv] for c, d, lv in checks]
    return _table(["编号", "含义", "级别"], rows)


def _prefixes(want: str):
    """区间文本里出现了哪些字母前缀（散文族用来判「同字母不同义」）。"""
    pre = set(_expand(want))
    pre |= {x for x in re.findall(r"(?<![A-Za-z])[A-Z]{1,2}(?![A-Za-z])", want)}
    return pre


def render_families(root: Path) -> str:
    fam = _load_json(root, "tools/family_registry.json")
    reg = _load_registry_yaml(root)
    checks = _load_registry(root)
    by_fam = {r["fam"]: r for r in fam["rows"]}
    order = [row[0] for row in reg["ranges"]]
    miss = [f for f in order if f not in by_fam]
    extra = [f for f in by_fam if f not in order]
    if miss:
        raise GenError("registry.yaml 里的族在 family_registry.json 找不到含义/定义处："
                       + "、".join(miss))
    if extra:
        raise GenError("family_registry.json 里的族在 registry.yaml 没有排序（表里会漏）："
                       + "、".join(extra))

    # 同字母不同义：一个字母出现在多行时，每行都必须写作用域，不许「一个字母指两样东西」
    seen = {}
    for key, want, _df, _pat, scope in reg["ranges"]:
        for pre in _prefixes(want):
            seen.setdefault(pre, []).append((key, scope))
    vague = {pre: rows for pre, rows in seen.items()
             if len(rows) > 1 and any(sc.strip() in ("", "--") for _k, sc in rows)}
    if vague:
        raise GenError("这些字母在多行出现却没写作用域（表会让人分不清指哪个）："
                       + "；".join(f"{pre}→{'、'.join(k for k, _ in rows)}"
                                   for pre, rows in vague.items()))

    rows = []
    for key, want, def_file, pat, scope in reg["ranges"]:
        spec = by_fam[key]
        shown = want
        if key == "CK":
            got = _compress("CK", [int(c[0][2:]) for c in checks])
            if got != want:
                raise GenError(f"族 CK 区间口径不一致：registry.yaml 写「{want}」，"
                               f"check_registry.py 实测「{got}」")
            shown = got
        elif pat.strip() not in ("", "--"):
            measured = _measure(root, def_file, pat)
            got = "、".join(_compress(pre, ids) for pre, ids in sorted(measured.items()))
            if got != want:
                raise GenError(f"族 {key} 区间与正文实测不符：registry.yaml 写「{want}」，"
                               f"{def_file} 实测「{got}」（改正文，或改 registry 并说明）")
            shown = got
        rows.append([shown, spec["what"], spec["where"], scope])
    return _table(["族", "含义", "定义处", "作用域"], rows)


RENDERERS = {"render_toc": render_toc, "render_checks": render_checks,
             "render_families": render_families}


# ---------------------------------------------------------------- 块读写

def _read_blocks(text: str, name: str):
    b, e = BEGIN.format(name=name), END.format(name=name)
    i, j = text.find(b), text.find(e)
    if i < 0 or j < 0 or j < i:
        return None
    inner_start = i + len(b)
    return inner_start, j, text[i:j + len(e)]


def block_body(text: str, name: str):
    """返回块内正文（不含标记行），块不存在返回 None。"""
    got = _read_blocks(text, name)
    if got is None:
        return None
    start, end, _raw = got
    return text[start:end]


def _body_first_line(text: str, name: str) -> int:
    """块体首行在文档里的行号（1 基）；标记找不到返回 0。"""
    mark = BEGIN.format(name=name)
    i = text.find(mark)
    if i < 0:
        return 0
    return text.count("\n", 0, i) + 2  # begin 行号 + 1


def _diff_win(x, y):
    """返回首个差异字符位置与两侧上下文窗口，避免长行只截前 60 字看不出差在哪。"""
    n = min(len(x), len(y))
    pos = next((i for i in range(n) if x[i] != y[i]), n)
    a = max(0, pos - 10)
    return pos, x[a:pos + 14], y[a:pos + 14]


def compare(root: Path):
    """重算三块并比对：返回 [(ok:bool, doc, name, msg)]。"""
    res = []
    for doc, name, fn in BLOCKS:
        p = root / doc
        if not p.is_file():
            res.append((False, doc, name, f"文档缺失：{doc}"))
            continue
        text = p.read_text(encoding="utf-8")
        cur = block_body(text, name)
        if cur is None:
            res.append((False, doc, name,
                        f"生成块标记缺失（{doc} 的 {name} 表已脱离脚本）"))
            continue
        try:
            want = "\n" + RENDERERS[fn](root) + "\n"
        except GenError as e:
            res.append((False, doc, name, f"源数据不足，拒绝重算：{e}"))
            continue
        if cur == want:
            res.append((True, doc, name, f"{len(want.strip().splitlines())} 行一致"))
        else:
            a, bb = cur.strip().splitlines(), want.strip().splitlines()
            base = _body_first_line(text, name)
            diff = next(((k, x, y) for k, (x, y) in enumerate(zip(a, bb)) if x != y), None)
            if diff:
                k, x, y = diff
                pos, sx, sy = _diff_win(x, y)
                where = f"第 {base + k} 行" if base else "与重算结果"
                msg = (f"{where}不一致（首个差异在第 {pos + 1} 字符）："
                       f"现文「…{sx}…」 应为「…{sy}…」")
            else:
                k = min(len(a), len(bb)) + 1
                msg = f"行数不一致（从第 {base + k} 行起）：现文 {len(a)} 行，应为 {len(bb)} 行"
            res.append((False, doc, name, msg))
    return res


def write_all(root: Path) -> int:
    """就地重渲染；任一块缺标记或源不足 → 一个文件都不写。

    同一文档可能有多块（13 章有 checks + families），必须先在内存里累积，
    最后每个文档只落盘一次——否则后一块会拿旧文本覆盖前一块的改动。
    """
    per_doc, changed = {}, set()
    for doc, name, fn in BLOCKS:
        p = root / doc
        if not p.is_file():
            raise GenError(f"文档缺失：{doc}")
        text = per_doc.get(doc) or p.read_text(encoding="utf-8")
        cur = block_body(text, name)
        if cur is None:
            raise GenError(f"{doc} 缺少生成块标记 {name}（先人工放标记，脚本不猜位置）")
        want = "\n" + RENDERERS[fn](root) + "\n"
        if cur != want:
            text = text.replace(cur, want, 1)
            changed.add(doc)
        per_doc[doc] = text
    for doc in changed:
        (root / doc).write_text(per_doc[doc], encoding="utf-8")
    return len(changed)


def main(argv):
    if len(argv) >= 2 and argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    if len(argv) < 2:
        print(__doc__)
        return 2
    root = Path(argv[1]).resolve()
    if not root.is_dir():
        print(f"[gen] 目录不存在：{root}")
        return 2
    flags = set(argv[2:])
    unknown = flags - {"--check", "--emit"}
    if unknown:
        print(f"[gen] 未知参数：{' '.join(sorted(unknown))}")
        print(__doc__)
        return 2
    if len(flags) != 1:
        print("[gen] 必须二选一：--check（只比对不落盘）或 --emit（重写三块）；不给默认动作")
        return 2

    if "--check" in flags:
        bad = 0
        for ok, doc, name, msg in compare(root):
            tag = "OK  " if ok else "DIFF"
            print(f"[gen] {tag} {doc} #{name}: {msg}")
            bad += 0 if ok else 1
        print(f"[gen] 三块比对：{'一致' if bad == 0 else f'{bad} 块不一致'}")
        return 0 if bad == 0 else 1

    try:
        n = write_all(root)
    except GenError as e:
        print(f"[gen] 拒绝生成（零写入）：{e}")
        return 3
    print(f"[gen] 重渲染完成：{n} 个文件有变更")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
